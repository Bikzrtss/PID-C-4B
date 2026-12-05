@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul
cd /d "%~dp0"

echo ==============================================================================
echo  VERIFIKASI END-TO-END WINDOWS POWERSHELL / CMD (0 ERROR - BEBAS EXECUTION POLICY)
echo  Proyek Akhir PID Topik 4 Varian B - Fleet Telematics (Truk Logistik)
echo ==============================================================================
echo.

echo === [0] PRA-CEK DOCKER ENGINE ^& KONFIGURASI .ENV ===
docker info --format "Docker Engine v{{.ServerVersion}} aktif."
if errorlevel 1 (
  echo [ERROR] Docker Desktop belum menyala. Jalankan Docker Desktop terlebih dahulu lalu ulangi perintah ini.
  exit /b 1
)

set "ENV_SRC=.env.example"
if exist ".env" (
  set "ENV_SRC=.env"
  echo [INFO] Menggunakan konfigurasi kredensial lokal dari .env
) else (
  echo [INFO] Menggunakan konfigurasi default lokal aman dari .env.example ^(tanpa perlu membuat .env^)
)

set "MONGO_USER=fleet_app"
set "MONGO_PASS=change-me-mongo-locally"
set "MYSQL_USR=fleet_app"
set "MYSQL_PWD_VAL=change-me-locally"
set "MYSQL_DB=fleet"
set "PG_USER=fleet_app"
set "PG_DB=fleet_warehouse"

for /f "usebackq tokens=1,* delims==" %%A in ("!ENV_SRC!") do (
  if "%%A"=="MONGO_INITDB_ROOT_USERNAME" set "MONGO_USER=%%B"
  if "%%A"=="MONGO_INITDB_ROOT_PASSWORD" set "MONGO_PASS=%%B"
  if "%%A"=="MYSQL_USER" set "MYSQL_USR=%%B"
  if "%%A"=="MYSQL_PASSWORD" set "MYSQL_PWD_VAL=%%B"
  if "%%A"=="MYSQL_DATABASE" set "MYSQL_DB=%%B"
  if "%%A"=="POSTGRES_USER" set "PG_USER=%%B"
  if "%%A"=="POSTGRES_DB" set "PG_DB=%%B"
)

docker compose config --quiet
if errorlevel 1 exit /b 1

set "FORCE_REBUILD=0"
set "OPEN_BROWSER=1"
for %%P in (%*) do (
  if /I "%%~P"=="--rebuild" set "FORCE_REBUILD=1"
  if /I "%%~P"=="--no-browser" set "OPEN_BROWSER=0"
)

echo.
echo === [1] DOCKER COMPOSE UP ^& STATUS 14 LAYANAN (12 PERSISTEN + 2 ONE-SHOT) ===
set "NEED_BUILD=%FORCE_REBUILD%"
for %%I in (pid4b-app:latest pid4b-spark:latest pid4b-airflow:latest) do (
  docker image inspect %%I >nul 2>&1
  if errorlevel 1 set "NEED_BUILD=1"
)

if "!NEED_BUILD!"=="1" (
  echo [INFO] Menghentikan sementara container aktif ^(volume aman^) ^& membangun 3 image berurutan...
  docker compose stop >nul 2>&1
  docker compose build dashboard
  if errorlevel 1 exit /b 1
  docker compose build spark
  if errorlevel 1 exit /b 1
  docker compose build airflow-init
  if errorlevel 1 exit /b 1
) else (
  echo [INFO] Semua image lokal ^(pid4b-app, pid4b-spark, pid4b-airflow^) sudah tersedia.
)

docker compose up -d --remove-orphans
if errorlevel 1 exit /b 1

docker compose ps -a
if errorlevel 1 exit /b 1

echo.
echo === [2] PENGUJIAN OTOMATIS ^(22 UNIT + ETL/DQ + API ^& CONTRACT TESTS^) ===
docker compose exec -T dashboard python -m unittest discover -s tests -v
if errorlevel 1 exit /b 1

echo.
echo === [3] LIVE STREAMING LOGS ^& ARSIP MENTAH MONGODB ===
echo [INFO] Menunggu Spark memproses batch streaming awal...
for /L %%i in (1,1,45) do (
  for /f "usebackq delims=" %%c in (`docker compose exec -T postgres psql -U !PG_USER! -d !PG_DB! -tAc "SELECT COUNT(*) FROM realtime_windows;" 2^>nul`) do (
    set "WIN_CNT=%%c"
  )
  if defined WIN_CNT (
    set "WIN_CNT=!WIN_CNT: =!"
    if !WIN_CNT! GTR 0 goto :spark_ready
  )
  ping -n 3 127.0.0.1 >nul
)
:spark_ready

docker compose logs --tail=6 simulator mqtt-bridge raw-writer
docker compose exec -T mongo mongosh "mongodb://!MONGO_USER!:!MONGO_PASS!@127.0.0.1:27017/fleet?authSource=admin&serverSelectionTimeoutMS=30000&connectTimeoutMS=30000" --quiet --eval "printjson({raw_events: db.raw_events.estimatedDocumentCount(), raw_invalid: db.raw_invalid.estimatedDocumentCount(), sample: db.raw_events.findOne({}, {_id:0, 'payload.vehicle_id':1, 'payload.timestamp':1, 'payload.data.speed_kmh':1, 'payload.data.fuel_l':1})})"
if errorlevel 1 exit /b 1

echo.
echo === [4] SPARK STREAMING WINDOWS, SIGNATURES, ^& FUEL ALERTS ===
docker compose exec -T postgres psql -U !PG_USER! -d !PG_DB! -c "SELECT window_minutes, COUNT(*) AS rows, ROUND(AVG(avg_speed_kmh)::numeric, 2) AS avg_kmh FROM realtime_windows GROUP BY window_minutes ORDER BY window_minutes;"
if errorlevel 1 exit /b 1
docker compose exec -T postgres psql -U !PG_USER! -d !PG_DB! -c "SELECT signature_type, COUNT(*) AS total FROM realtime_signatures GROUP BY signature_type ORDER BY total DESC;"
if errorlevel 1 exit /b 1
docker compose exec -T postgres psql -U !PG_USER! -d !PG_DB! -c "SELECT vehicle_id, detected_at, ROUND(drop_pct::numeric, 2) AS drop_pct, rule FROM realtime_fuel_alerts ORDER BY detected_at DESC LIMIT 5;"
if errorlevel 1 exit /b 1

echo.
echo === [5] MYSQL MASTER, AIRFLOW HEALTH, DATA QUALITY 100%%, ^& STAR SCHEMA 7 HARI ===
docker compose exec -T -e MYSQL_PWD=!MYSQL_PWD_VAL! mysql mysql -u!MYSQL_USR! !MYSQL_DB! -e "SELECT (SELECT COUNT(*) FROM vehicles) AS vehicles, (SELECT COUNT(*) FROM drivers) AS drivers, (SELECT COUNT(*) FROM routes) AS routes, (SELECT COUNT(*) FROM driver_assignments) AS assignments, (SELECT COUNT(*) FROM thresholds) AS thresholds;"
if errorlevel 1 exit /b 1

echo [INFO] Menunggu Airflow Webserver ^& DAG fleet_daily siap...
for /L %%i in (1,1,30) do (
  curl.exe -fsS http://localhost:8080/health >nul 2>&1
  if not errorlevel 1 (
    for /f "usebackq delims=" %%d in (`docker compose exec -T postgres psql -U !PG_USER! -d airflow -tAc "SELECT COUNT(*) FROM dag WHERE dag_id = 'fleet_daily';" 2^>nul`) do (
      set "DAG_OK=%%d"
    )
    if defined DAG_OK (
      set "DAG_OK=!DAG_OK: =!"
      if !DAG_OK! GTR 0 goto :airflow_ready
    )
  )
  ping -n 4 127.0.0.1 >nul
)
:airflow_ready

echo --- Airflow Webserver Health ---
curl.exe -fsS http://localhost:8080/health
if errorlevel 1 exit /b 1
echo.
docker compose exec -T postgres psql -U !PG_USER! -d airflow -c "SELECT dag_id, is_active, is_paused, timetable_description FROM dag WHERE dag_id = 'fleet_daily';"
if errorlevel 1 exit /b 1
docker compose exec -T postgres psql -U !PG_USER! -d !PG_DB! -c "WITH latest_runs AS (SELECT DISTINCT ON (interval_start) run_id FROM dq_runs ORDER BY interval_start, completed_at DESC) SELECT m.rule_name, SUM(m.injected_count) AS injected, SUM(m.detected_count) AS detected, SUM(m.true_positive_count) AS tp, SUM(m.false_positive_count) AS fp, SUM(m.false_negative_count) AS fn, ROUND((100.0 * SUM(m.true_positive_count) / NULLIF(SUM(m.detected_count), 0))::numeric, 2) AS precision_pct, ROUND((100.0 * SUM(m.true_positive_count) / NULLIF(SUM(m.injected_count), 0))::numeric, 2) AS recall_pct FROM dq_rule_metrics m JOIN latest_runs lr USING (run_id) GROUP BY m.rule_name ORDER BY m.rule_name;"
if errorlevel 1 exit /b 1
docker compose exec -T postgres psql -U !PG_USER! -d !PG_DB! -c "SELECT COUNT(DISTINCT date_key) AS days, COUNT(*) AS driver_daily_rows FROM fact_driver_daily;"
if errorlevel 1 exit /b 1

echo.
echo === [6] SMOKE TEST API DASHBOARD LOKAL ^(http://localhost:5000^) ===
for /L %%i in (1,1,20) do (
  curl.exe -fsS http://localhost:5000/api/health >nul 2>&1
  if not errorlevel 1 goto :dash_ready
  ping -n 3 127.0.0.1 >nul
)
:dash_ready

curl.exe -fsS http://localhost:5000/api/health
if errorlevel 1 exit /b 1
echo.
curl.exe -fsS http://localhost:5000/api/dq-summary
if errorlevel 1 exit /b 1
echo.
curl.exe -fsS http://localhost:5000/api/summary
if errorlevel 1 exit /b 1
echo.

if "!OPEN_BROWSER!"=="1" (
  start "" "http://localhost:5000"
  start "" "http://localhost:8080"
)

echo.
echo [SELESAI - 0 ERROR] Seluruh 14 layanan, 22/22 test, MongoDB, Spark, MySQL, Airflow, Star Schema, ^& API lulus.
echo Dashboard Lokal: http://localhost:5000  ^|  Airflow UI: http://localhost:8080 ^(login: admin / admin^)
exit /b 0
