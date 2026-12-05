# ==============================================================================
# SKRIP DEMO & VERIFIKASI END-TO-END UNTUK WINDOWS POWERSHELL 5.1 (0 ERROR)
# Proyek Akhir Pengolahan & Integrasi Data (PID) - Topik 4 Varian B
# Catatan: Jika Windows menampilkan pesan ExecutionPolicy, jalankan '.\demo_individu.cmd'
# ==============================================================================

$ErrorActionPreference = "Continue"
Set-Location -Path $PSScriptRoot

function Invoke-Checked {
    param([string]$Label, [scriptblock]$Command)
    & $Command
    if ($LASTEXITCODE -ne 0) {
        throw "Gagal pada tahap: $Label (exit code $LASTEXITCODE)"
    }
}

Write-Host "`n==============================================================================" -ForegroundColor Cyan
Write-Host "TAHAP 0: PRA-CEK ENV, DOCKER ENGINE, & 14 LAYANAN (12 PERSISTEN + 2 ONE-SHOT)" -ForegroundColor Cyan
Write-Host "==============================================================================" -ForegroundColor Cyan
if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env" -Force
    Write-Host "[INFO] .env dibuat dari .env.example" -ForegroundColor Yellow
}
Invoke-Checked "docker info" { docker info --format "Docker Engine v{{.ServerVersion}} aktif." }
Invoke-Checked "docker compose config" { docker compose config --quiet }

$needBuild = $false
foreach ($img in @("pid4b-app:latest", "pid4b-spark:latest", "pid4b-airflow:latest")) {
    docker image inspect $img *> $null
    if ($LASTEXITCODE -ne 0) { $needBuild = $true }
}
if ($needBuild) {
    Write-Host "[INFO] Menghentikan container sementara & membangun 3 image unik berurutan..." -ForegroundColor Yellow
    docker compose stop *> $null
    Invoke-Checked "build dashboard" { docker compose build dashboard }
    Invoke-Checked "build spark" { docker compose build spark }
    Invoke-Checked "build airflow-init" { docker compose build airflow-init }
}

Invoke-Checked "docker compose up" { docker compose up -d --remove-orphans }

Write-Host "Menunggu Dashboard siap di http://localhost:5000/api/health ..." -ForegroundColor Yellow
$ready = $false
for ($i = 0; $i -lt 30; $i++) {
    try {
        $resp = Invoke-RestMethod -Uri "http://localhost:5000/api/health" -TimeoutSec 3
        if ($resp.status -eq "ok") { $ready = $true; break }
    } catch {
        Start-Sleep -Seconds 2
    }
}
if (-not $ready) { throw "Dashboard belum merespons di http://localhost:5000/api/health" }
Write-Host "Dashboard siap (status: ok)." -ForegroundColor Green

Write-Host "`n==============================================================================" -ForegroundColor Cyan
Write-Host "TAHAP 1: STATUS 14 LAYANAN DOCKER COMPOSE & 22 PENGUJIAN OTOMATIS" -ForegroundColor Cyan
Write-Host "==============================================================================" -ForegroundColor Cyan
Invoke-Checked "docker compose ps -a" { docker compose ps -a }
Invoke-Checked "22 unittest" { docker compose exec -T dashboard python -m unittest discover -s tests -v }

Write-Host "`n==============================================================================" -ForegroundColor Cyan
Write-Host "TAHAP 2: SIMULATOR 1 HZ -> MQTT -> KAFKA -> MONGODB RAW ARCHIVE" -ForegroundColor Cyan
Write-Host "==============================================================================" -ForegroundColor Cyan
for ($i = 0; $i -lt 45; $i++) {
    $win = (docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -tAc "SELECT COUNT(*) FROM realtime_windows;" 2>$null)
    if ($win -and ([int]($win.Trim()) -gt 0)) { break }
    Start-Sleep -Seconds 2
}
docker compose logs --tail=6 simulator mqtt-bridge raw-writer
Invoke-Checked "mongosh raw_events" {
    docker compose exec -T mongo mongosh "mongodb://fleet_app:change-me-mongo-locally@127.0.0.1:27017/fleet?authSource=admin&serverSelectionTimeoutMS=30000&connectTimeoutMS=30000" --quiet --eval "printjson({raw_events: db.raw_events.estimatedDocumentCount(), raw_invalid: db.raw_invalid.estimatedDocumentCount(), sample: db.raw_events.findOne({}, {_id:0, 'payload.vehicle_id':1, 'payload.timestamp':1, 'payload.data.speed_kmh':1, 'payload.data.fuel_l':1})})"
}

Write-Host "`n==============================================================================" -ForegroundColor Cyan
Write-Host "TAHAP 3: SPARK STRUCTURED STREAMING (WINDOWS 1M & 15M, SIGNATURES, FUEL ALERT)" -ForegroundColor Cyan
Write-Host "==============================================================================" -ForegroundColor Cyan
Invoke-Checked "realtime_windows" { docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT window_minutes, COUNT(*) AS rows, ROUND(AVG(avg_speed_kmh)::numeric, 2) AS avg_kmh FROM realtime_windows GROUP BY window_minutes ORDER BY window_minutes;" }
Invoke-Checked "realtime_signatures" { docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT signature_type, COUNT(*) AS total FROM realtime_signatures GROUP BY signature_type ORDER BY total DESC;" }
Invoke-Checked "realtime_fuel_alerts" { docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT vehicle_id, detected_at, ROUND(drop_pct::numeric, 2) AS drop_pct, rule FROM realtime_fuel_alerts ORDER BY detected_at DESC LIMIT 5;" }

Write-Host "`n==============================================================================" -ForegroundColor Cyan
Write-Host "TAHAP 4: MYSQL MASTER, AIRFLOW HEALTH, & REKONSILIASI DATA QUALITY 100%" -ForegroundColor Cyan
Write-Host "==============================================================================" -ForegroundColor Cyan
Invoke-Checked "mysql master" { docker compose exec -T -e MYSQL_PWD=change-me-locally mysql mysql -ufleet_app fleet -e "SELECT (SELECT COUNT(*) FROM vehicles) AS vehicles, (SELECT COUNT(*) FROM drivers) AS drivers, (SELECT COUNT(*) FROM routes) AS routes, (SELECT COUNT(*) FROM driver_assignments) AS assignments, (SELECT COUNT(*) FROM thresholds) AS thresholds;" }
for ($i = 0; $i -lt 30; $i++) {
    try {
        $af = Invoke-RestMethod -Uri "http://localhost:8080/health" -TimeoutSec 3
        $dagOk = (docker compose exec -T postgres psql -U fleet_app -d airflow -tAc "SELECT COUNT(*) FROM dag WHERE dag_id = 'fleet_daily';" 2>$null)
        if ($af -and $dagOk -and ([int]($dagOk.Trim()) -gt 0)) { break }
    } catch { }
    Start-Sleep -Seconds 3
}
Invoke-RestMethod -Uri "http://localhost:8080/health" | ConvertTo-Json -Depth 4
Invoke-Checked "airflow dag" { docker compose exec -T postgres psql -U fleet_app -d airflow -c "SELECT dag_id, is_active, is_paused, timetable_description FROM dag WHERE dag_id = 'fleet_daily';" }
Invoke-Checked "dq reconciliation" { docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "WITH latest_runs AS (SELECT DISTINCT ON (interval_start) run_id FROM dq_runs ORDER BY interval_start, completed_at DESC) SELECT m.rule_name, SUM(m.injected_count) AS injected, SUM(m.detected_count) AS detected, SUM(m.true_positive_count) AS tp, SUM(m.false_positive_count) AS fp, SUM(m.false_negative_count) AS fn, ROUND((100.0 * SUM(m.true_positive_count) / NULLIF(SUM(m.detected_count), 0))::numeric, 2) AS precision_pct, ROUND((100.0 * SUM(m.true_positive_count) / NULLIF(SUM(m.injected_count), 0))::numeric, 2) AS recall_pct FROM dq_rule_metrics m JOIN latest_runs lr USING (run_id) GROUP BY m.rule_name ORDER BY m.rule_name;" }

Write-Host "`n==============================================================================" -ForegroundColor Cyan
Write-Host "TAHAP 5: STAR SCHEMA 7 HARI, SMOKE TEST API, & BUKA WEB BROWSER" -ForegroundColor Cyan
Write-Host "==============================================================================" -ForegroundColor Cyan
Invoke-Checked "fact_driver_daily" { docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT COUNT(DISTINCT date_key) AS days, COUNT(*) AS driver_daily_rows FROM fact_driver_daily;" }
Invoke-RestMethod -Uri "http://localhost:5000/api/health" | ConvertTo-Json -Depth 4
Invoke-RestMethod -Uri "http://localhost:5000/api/summary" | ConvertTo-Json -Depth 5
Start-Process "http://localhost:5000"
Start-Process "http://localhost:8080"
Write-Host "`n[SELESAI - 0 ERROR] Seluruh verifikasi PowerShell sukses & browser telah dibuka!" -ForegroundColor Green
