#!/usr/bin/env bash
# ==============================================================================
# Skrip Verifikasi Demo End-to-End untuk Terminal VS Code (Git Bash / WSL)
# Proyek Akhir PID Topik 4 Varian B — Fleet Telematics (Truk Logistik)
# ==============================================================================
set -euo pipefail

mkdir -p docs/evidence
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
COMMIT_SHA="$(git rev-parse --short HEAD 2>/dev/null || echo 'no-git')"
LOG_FILE="docs/evidence/run_${STAMP}_${COMMIT_SHA}.log"

exec > >(tee -a "$LOG_FILE") 2>&1

echo "=== [0] METADATA EKSEKUSI ==="
echo "Timestamp UTC : $STAMP"
echo "Git Commit    : $COMMIT_SHA"
test -f .env || cp .env.example .env
docker compose config --quiet

echo ""
echo "=== [1] DOCKER COMPOSE UP & STATUS 14 LAYANAN (12 PERSISTEN + 2 ONE-SHOT) ==="
docker compose up --build -d
docker compose ps -a
docker compose logs --tail=20 backfill airflow-init

echo ""
echo "=== [2] PENGUJIAN OTOMATIS (UNIT + ETL/DQ + API CONTRACT TESTS) ==="
docker compose exec -T dashboard python -m unittest discover -s tests -v

echo ""
echo "=== [3] LIVE STREAMING LOGS & ARSIP MENTAH MONGODB ==="
docker compose logs --tail=10 simulator mqtt-bridge raw-writer spark
docker compose exec -T mongo mongosh -u fleet_app -p change-me-mongo-locally \
  --authenticationDatabase admin fleet --quiet --eval \
  "printjson({raw_events: db.raw_events.countDocuments(), raw_invalid: db.raw_invalid.countDocuments(), sample: db.raw_events.findOne({}, {_id:0, 'payload.event_id':1, 'payload.vehicle_id':1, 'payload.timestamp':1, 'payload.data.speed_kmh':1, 'payload.data.fuel_l':1})})"

echo ""
echo "=== [4] SPARK STREAMING WINDOWS, SIGNATURES, & FUEL ALERTS ==="
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c \
  "SELECT window_minutes, COUNT(*) AS rows, ROUND(AVG(avg_speed_kmh)::numeric, 2) AS avg_kmh FROM realtime_windows GROUP BY window_minutes ORDER BY window_minutes;"
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c \
  "SELECT signature_type, COUNT(*) AS total FROM realtime_signatures GROUP BY signature_type ORDER BY total DESC;"
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c \
  "SELECT vehicle_id, detected_at, ROUND(drop_pct::numeric, 2) AS drop_pct, rule FROM realtime_fuel_alerts ORDER BY detected_at DESC LIMIT 5;"

echo ""
echo "=== [5] MYSQL MASTER, AIRFLOW DAG, DATA QUALITY, & STAR SCHEMA 7 HARI ==="
docker compose exec -T mysql mysql -ufleet_app -pchange-me-locally fleet -e \
  "SELECT (SELECT COUNT(*) FROM vehicles) AS vehicles, (SELECT COUNT(*) FROM drivers) AS drivers, (SELECT COUNT(*) FROM routes) AS routes, (SELECT COUNT(*) FROM driver_assignments) AS assignments, (SELECT COUNT(*) FROM thresholds) AS thresholds;"
docker compose exec -T airflow-webserver airflow dags list-runs -d fleet_daily
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c \
  "SELECT COUNT(DISTINCT date_key) AS days, COUNT(*) AS driver_daily_rows FROM fact_driver_daily;"

echo ""
echo "=== [6] SMOKE TEST API DASHBOARD LOKAL (http://localhost:5000) ==="
curl -fsS http://localhost:5000/api/health
echo ""
curl -fsS http://localhost:5000/api/dq-summary
echo ""
curl -fsS http://localhost:5000/api/summary
echo ""
echo "[SELESAI] Log bukti tersimpan di: $LOG_FILE"
echo "Buka Dashboard Lokal: http://localhost:5000 | Airflow UI: http://localhost:8080"
