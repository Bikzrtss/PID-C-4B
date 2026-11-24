# ==============================================================================
# SKRIP DEMO INDIVIDU FULL END-TO-END (0 ERROR)
# Proyek Akhir Pengolahan & Integrasi Data (PID) - Topik 4 Varian B
# Bimo Satrio (245150307111060)
# ==============================================================================

$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

Write-Host "`n==============================================================================" -ForegroundColor Cyan
Write-Host "TAHAP 0: PASTIKAN DOCKER ENGINE & 12 CONTAINER AKTIF" -ForegroundColor Cyan
Write-Host "==============================================================================" -ForegroundColor Cyan
docker info --format "Docker Engine v{{.ServerVersion}} aktif."
docker compose up -d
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
Write-Host "TAHAP 1: ARTEFAK 6 TAHAP WORKFLOW & UNIT TEST TDD (10 TESTS)" -ForegroundColor Cyan
Write-Host "==============================================================================" -ForegroundColor Cyan
Get-ChildItem -Path AGENT.md, spec.md, slides.pdf, video-demo.link, docs\*, tickets\*, refleksi\* | Select-Object Name, Length | Format-Table -AutoSize
docker compose exec -T dashboard python -m unittest discover -s tests -v

Write-Host "`n==============================================================================" -ForegroundColor Cyan
Write-Host "TAHAP 2: STATUS 12 SERVICE DOCKER COMPOSE LOKAL" -ForegroundColor Cyan
Write-Host "==============================================================================" -ForegroundColor Cyan
docker compose ps

Write-Host "`n==============================================================================" -ForegroundColor Cyan
Write-Host "TAHAP 3: SIMULATOR IOT 1 HZ -> MQTT -> KAFKA -> MONGODB RAW ARCHIVE" -ForegroundColor Cyan
Write-Host "==============================================================================" -ForegroundColor Cyan
docker compose logs --tail=6 simulator mqtt-bridge raw-writer
docker compose exec -T mongo mongosh -u fleet_app -p change-me-mongo-locally --authenticationDatabase admin fleet --quiet --eval "printjson({raw_events_count: db.raw_events.countDocuments(), raw_invalid_count: db.raw_invalid.countDocuments(), sample_event: db.raw_events.findOne({}, {_id:0, 'payload.event_id':1, 'payload.vehicle_id':1, 'payload.driver_id':1, 'payload.route_id':1, 'payload.timestamp':1, 'payload.data.speed_kmh':1, 'payload.data.accel_ms2':1, 'payload.data.fuel_l':1, 'payload.data.engine_temp_c':1})})"

Write-Host "`n==============================================================================" -ForegroundColor Cyan
Write-Host "TAHAP 4: SPARK STRUCTURED STREAMING (WINDOWS 1M & 15M, SIGNATURES, FUEL ALERT)" -ForegroundColor Cyan
Write-Host "==============================================================================" -ForegroundColor Cyan
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT window_minutes, COUNT(*) AS total_rows, ROUND(AVG(avg_speed_kmh)::numeric, 2) AS mean_speed_kmh, COUNT(*) FILTER (WHERE COALESCE(last_speed_kmh, avg_speed_kmh) > 1.0) AS moving_rows, COUNT(*) FILTER (WHERE COALESCE(last_speed_kmh, avg_speed_kmh) <= 1.0) AS stopped_rows FROM realtime_windows GROUP BY window_minutes ORDER BY window_minutes;"
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT signature_type, COUNT(*) AS total_events, ROUND(MIN(measured_value)::numeric, 2) AS min_val, ROUND(MAX(measured_value)::numeric, 2) AS max_val FROM realtime_signatures GROUP BY signature_type ORDER BY total_events DESC;"
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT vehicle_id, detected_at, ROUND(start_fuel_l::numeric, 2) AS start_l, ROUND(end_fuel_l::numeric, 2) AS end_l, ROUND(drop_pct::numeric, 2) AS drop_pct, rule FROM realtime_fuel_alerts ORDER BY detected_at DESC LIMIT 5;"

Write-Host "`n==============================================================================" -ForegroundColor Cyan
Write-Host "TAHAP 5: MYSQL MASTER DB, AIRFLOW DAG FLEET_DAILY, & DATA QUALITY 100%" -ForegroundColor Cyan
Write-Host "==============================================================================" -ForegroundColor Cyan
docker compose exec -T mysql mysql -ufleet_app -pchange-me-locally fleet -e "SELECT (SELECT COUNT(*) FROM vehicles) AS vehicles, (SELECT COUNT(*) FROM drivers) AS drivers, (SELECT COUNT(*) FROM routes) AS routes, (SELECT COUNT(*) FROM driver_assignments) AS assignments, (SELECT COUNT(*) FROM thresholds) AS thresholds;"
docker compose exec -T airflow-webserver airflow dags list-runs -d fleet_daily
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "WITH latest_runs AS (SELECT DISTINCT ON (interval_start) run_id FROM dq_runs ORDER BY interval_start, completed_at DESC) SELECT m.rule_name, SUM(m.injected_count) AS injected, SUM(m.detected_count) AS detected, SUM(m.true_positive_count) AS tp, SUM(m.false_positive_count) AS fp, SUM(m.false_negative_count) AS fn, ROUND((100.0 * SUM(m.true_positive_count) / NULLIF(SUM(m.detected_count), 0))::numeric, 2) AS precision_pct, ROUND((100.0 * SUM(m.true_positive_count) / NULLIF(SUM(m.injected_count), 0))::numeric, 2) AS recall_pct FROM dq_rule_metrics m JOIN latest_runs lr USING (run_id) GROUP BY m.rule_name ORDER BY m.rule_name;"

Write-Host "`n==============================================================================" -ForegroundColor Cyan
Write-Host "TAHAP 6: STAR SCHEMA DATA WAREHOUSE & 3 TEMUAN ANALITIK 7 HARI" -ForegroundColor Cyan
Write-Host "==============================================================================" -ForegroundColor Cyan
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT 'dim_vehicle' AS table_name, COUNT(*) AS rows FROM dim_vehicle UNION ALL SELECT 'dim_driver', COUNT(*) FROM dim_driver UNION ALL SELECT 'dim_route', COUNT(*) FROM dim_route UNION ALL SELECT 'dim_date', COUNT(*) FROM dim_date UNION ALL SELECT 'dim_location', COUNT(*) FROM dim_location UNION ALL SELECT 'fact_telematics', COUNT(*) FROM fact_telematics UNION ALL SELECT 'fact_trip', COUNT(*) FROM fact_trip UNION ALL SELECT 'fact_driving_events', COUNT(*) FROM fact_driving_events UNION ALL SELECT 'fact_fuel_alerts', COUNT(*) FROM fact_fuel_alerts UNION ALL SELECT 'fact_driver_daily', COUNT(*) FROM fact_driver_daily;"
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "(SELECT 'TERBAIK' AS kategori, d.driver_id, d.display_name, v.vehicle_id, ROUND(SUM(f.distance_km)::numeric, 2) AS total_km, SUM(f.harsh_braking_count) AS brake, SUM(f.harsh_acceleration_count) AS accel, SUM(f.overspeed_count) AS over_spd, ROUND(AVG(f.score)::numeric, 2) AS avg_score FROM fact_driver_daily f JOIN dim_driver d USING (driver_key) JOIN dim_vehicle v USING (vehicle_key) GROUP BY d.driver_id, d.display_name, v.vehicle_id ORDER BY avg_score DESC, total_km DESC LIMIT 3) UNION ALL (SELECT 'TERBURUK' AS kategori, d.driver_id, d.display_name, v.vehicle_id, ROUND(SUM(f.distance_km)::numeric, 2) AS total_km, SUM(f.harsh_braking_count) AS brake, SUM(f.harsh_acceleration_count) AS accel, SUM(f.overspeed_count) AS over_spd, ROUND(AVG(f.score)::numeric, 2) AS avg_score FROM fact_driver_daily f JOIN dim_driver d USING (driver_key) JOIN dim_vehicle v USING (vehicle_key) GROUP BY d.driver_id, d.display_name, v.vehicle_id ORDER BY avg_score ASC, total_km ASC LIMIT 3);"
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT v.vehicle_id, r.route_id, ROUND(SUM(t.distance_km)::numeric, 2) AS distance_km, ROUND(SUM(t.valid_fuel_used_l)::numeric, 2) AS moving_fuel_l, ROUND((SUM(t.distance_km)/NULLIF(SUM(t.valid_fuel_used_l),0))::numeric, 2) AS km_per_liter, COALESCE(a.alert_episodes, 0) AS stationary_fuel_alerts FROM fact_trip t JOIN dim_vehicle v USING (vehicle_key) JOIN dim_route r USING (route_key) LEFT JOIN (SELECT vehicle_key, COUNT(*) AS alert_episodes FROM fact_fuel_alerts GROUP BY vehicle_key) a USING (vehicle_key) GROUP BY v.vehicle_id, r.route_id, a.alert_episodes ORDER BY stationary_fuel_alerts DESC, km_per_liter ASC LIMIT 6;"

Write-Host "`n==============================================================================" -ForegroundColor Cyan
Write-Host "TAHAP 7: HEALTHCHECK API & BUKA WEB DASHBOARD + AIRFLOW UI DI BROWSER" -ForegroundColor Cyan
Write-Host "==============================================================================" -ForegroundColor Cyan
Invoke-RestMethod -Uri "http://localhost:5000/api/health" | ConvertTo-Json -Depth 4
Start-Process "http://localhost:5000"
Start-Process "http://localhost:5000/api/summary"
Start-Process "http://localhost:8080"
Write-Host "`n[SELESAI] Semua verifikasi terminal sukses 0 error & tab browser telah dibuka!" -ForegroundColor Green
