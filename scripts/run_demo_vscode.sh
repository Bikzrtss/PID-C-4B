#!/usr/bin/env bash
# ==============================================================================
# Skrip Verifikasi Demo End-to-End untuk Terminal VS Code (Git Bash / WSL / DevContainer)
# Proyek Akhir PID Topik 4 Varian B — Fleet Telematics (Truk Logistik)
# ==============================================================================
set -euo pipefail

mkdir -p docs/evidence
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
COMMIT_SHA="$(git rev-parse --short HEAD 2>/dev/null || echo 'no-git')"
LOG_FILE="docs/evidence/run_${STAMP}_${COMMIT_SHA}.log"

exec > >(tee -a "$LOG_FILE") 2>&1

echo "=== [0] METADATA EKSEKUSI & PRA-CEK ==="
echo "Timestamp UTC : $STAMP"
echo "Git Commit    : $COMMIT_SHA"
ENV_SRC=".env.example"
if [ -f .env ]; then
  ENV_SRC=".env"
fi

# Hindari error credential helper VS Code Dev Container jika berjalan tanpa IPC socket
if [ -z "${REMOTE_CONTAINERS_IPC:-}" ] && grep -q "dev-containers-" "${HOME}/.docker/config.json" 2>/dev/null; then
  export DOCKER_CONFIG="/tmp/pid4b-docker-cfg"
  mkdir -p "$DOCKER_CONFIG"
  printf '{}\n' > "$DOCKER_CONFIG/config.json"
fi

# Muat variabel dari .env (jika ada) atau .env.example dengan aman (tahan CRLF)
set -a
# shellcheck disable=SC1091
source <(tr -d '\r' < "$ENV_SRC")
set +a

MONGO_USER="${MONGO_INITDB_ROOT_USERNAME:-fleet_app}"
MONGO_PASS="${MONGO_INITDB_ROOT_PASSWORD:-change-me-mongo-locally}"
MYSQL_USR="${MYSQL_USER:-fleet_app}"
MYSQL_PWD="${MYSQL_PASSWORD:-change-me-locally}"
MYSQL_DB="${MYSQL_DATABASE:-fleet}"
PG_USER="${POSTGRES_USER:-fleet_app}"
PG_DB="${POSTGRES_DB:-fleet_warehouse}"

docker compose config --quiet

# Deteksi container yang tersangkut (mis. pasca bentrok port) agar network dibuat ulang bersih
BROKEN_CONTAINERS="$(docker ps -a --filter 'label=com.docker.compose.project=pid4b-fleet' --format '{{.Names}} {{.Status}}' | awk '$2=="Created" || ($2=="Exited" && $3!="(0)") {print $1}' || true)"
DETACHED_MYSQL="$(docker inspect pid4b-fleet-mysql-1 --format '{{len .NetworkSettings.Networks}}' 2>/dev/null || echo 'ok')"
if [ -n "$BROKEN_CONTAINERS" ] || [ "$DETACHED_MYSQL" = "0" ]; then
  echo "[INFO] Ditemukan container tersangkut/kehilangan network — membersihkan container lama..."
  docker compose down --remove-orphans
fi

echo ""
echo "=== [1] DOCKER COMPOSE UP & STATUS 14 LAYANAN (12 PERSISTEN + 2 ONE-SHOT) ==="
FORCE_REBUILD=false
if [ "${1:-}" = "--rebuild" ]; then
  FORCE_REBUILD=true
fi

if [ "$FORCE_REBUILD" = true ] \
  || ! docker image inspect pid4b-app:latest >/dev/null 2>&1 \
  || ! docker image inspect pid4b-spark:latest >/dev/null 2>&1 \
  || ! docker image inspect pid4b-airflow:latest >/dev/null 2>&1; then
  echo "[INFO] Menghentikan sementara container aktif (volume tetap aman) lalu membangun 3 image secara berurutan..."
  docker compose stop >/dev/null 2>&1 || true
  docker compose build dashboard
  docker compose build spark
  docker compose build airflow-init
else
  echo "[INFO] Semua image lokal (pid4b-app, pid4b-spark, pid4b-airflow) sudah tersedia — melewati build ulang (pakai --rebuild jika ubah kode)."
fi
docker compose up -d --remove-orphans
docker compose ps -a
docker compose logs --tail=20 backfill airflow-init

echo ""
echo "=== [2] PENGUJIAN OTOMATIS (UNIT + ETL/DQ + API CONTRACT TESTS) ==="
docker compose exec -T dashboard python -m unittest discover -s tests -v

echo ""
echo "=== [3] LIVE STREAMING LOGS & ARSIP MENTAH MONGODB ==="
# Tunggu singkat agar simulator -> mqtt-bridge -> kafka -> spark sempat memproses batch awal
for i in $(seq 1 45); do
  WIN_CNT="$(docker compose exec -T postgres psql -U "$PG_USER" -d "$PG_DB" -tAc "SELECT COUNT(*) FROM realtime_windows;" 2>/dev/null | tr -d '[:space:]' || echo 0)"
  if [ "${WIN_CNT:-0}" -gt 0 ]; then
    break
  fi
  sleep 2
done

docker compose logs --tail=10 simulator mqtt-bridge raw-writer spark
docker compose exec -T mongo mongosh \
  "mongodb://${MONGO_USER}:${MONGO_PASS}@127.0.0.1:27017/fleet?authSource=admin&serverSelectionTimeoutMS=30000&connectTimeoutMS=30000" \
  --quiet --eval \
  "printjson({raw_events: db.raw_events.estimatedDocumentCount(), raw_invalid: db.raw_invalid.estimatedDocumentCount(), sample: db.raw_events.findOne({}, {_id:0, 'payload.event_id':1, 'payload.vehicle_id':1, 'payload.timestamp':1, 'payload.data.speed_kmh':1, 'payload.data.fuel_l':1})})"

echo ""
echo "=== [4] SPARK STREAMING WINDOWS, SIGNATURES, & FUEL ALERTS ==="
docker compose exec -T postgres psql -U "$PG_USER" -d "$PG_DB" -c \
  "SELECT window_minutes, COUNT(*) AS rows, ROUND(AVG(avg_speed_kmh)::numeric, 2) AS avg_kmh FROM realtime_windows GROUP BY window_minutes ORDER BY window_minutes;"
docker compose exec -T postgres psql -U "$PG_USER" -d "$PG_DB" -c \
  "SELECT signature_type, COUNT(*) AS total FROM realtime_signatures GROUP BY signature_type ORDER BY total DESC;"
docker compose exec -T postgres psql -U "$PG_USER" -d "$PG_DB" -c \
  "SELECT vehicle_id, detected_at, ROUND(drop_pct::numeric, 2) AS drop_pct, rule FROM realtime_fuel_alerts ORDER BY detected_at DESC LIMIT 5;"

echo ""
echo "=== [5] MYSQL MASTER, AIRFLOW DAG, DATA QUALITY, & STAR SCHEMA 7 HARI ==="
docker compose exec -T -e MYSQL_PWD="$MYSQL_PWD" mysql mysql -u"$MYSQL_USR" "$MYSQL_DB" -e \
  "SELECT (SELECT COUNT(*) FROM vehicles) AS vehicles, (SELECT COUNT(*) FROM drivers) AS drivers, (SELECT COUNT(*) FROM routes) AS routes, (SELECT COUNT(*) FROM driver_assignments) AS assignments, (SELECT COUNT(*) FROM thresholds) AS thresholds;"

# Tunggu Airflow Webserver healthy & DAG fleet_daily terdaftar di metadata DB (ringan, tanpa spawn CLI Python berulang)
for i in $(seq 1 30); do
  if curl -fsS http://localhost:8080/health >/dev/null 2>&1; then
    DAG_OK="$(docker compose exec -T postgres psql -U "$PG_USER" -d airflow -tAc "SELECT COUNT(*) FROM dag WHERE dag_id = 'fleet_daily';" 2>/dev/null | tr -d '[:space:]' || echo 0)"
    if [ "${DAG_OK:-0}" -gt 0 ]; then
      break
    fi
  fi
  sleep 3
done
echo "--- Airflow Webserver Health ---"
curl -fsS http://localhost:8080/health
echo ""
docker compose exec -T postgres psql -U "$PG_USER" -d airflow -c \
  "SELECT dag_id, is_active, is_paused, timetable_description FROM dag WHERE dag_id = 'fleet_daily';"
docker compose exec -T postgres psql -U "$PG_USER" -d airflow -c \
  "SELECT dag_id, run_id, state, execution_date FROM dag_run WHERE dag_id = 'fleet_daily' ORDER BY execution_date DESC LIMIT 5;"

docker compose exec -T postgres psql -U "$PG_USER" -d "$PG_DB" -c \
  "SELECT COUNT(DISTINCT date_key) AS days, COUNT(*) AS driver_daily_rows FROM fact_driver_daily;"

echo ""
echo "=== [6] SMOKE TEST API DASHBOARD LOKAL (http://localhost:5000) ==="
for i in $(seq 1 20); do
  if curl -fsS http://localhost:5000/api/health >/dev/null 2>&1; then
    break
  fi
  sleep 2
done
curl -fsS http://localhost:5000/api/health
echo ""
curl -fsS http://localhost:5000/api/dq-summary
echo ""
curl -fsS http://localhost:5000/api/summary
echo ""
echo "[SELESAI - 0 ERROR] Log bukti tersimpan di: $LOG_FILE"
echo "Buka Dashboard Lokal: http://localhost:5000 | Airflow UI: http://localhost:8080 (login: admin / admin)"
