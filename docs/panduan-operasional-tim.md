# Panduan Operasional Tim 3 Anggota — Proyek Akhir PID Topik 4B (Truk Logistik)

- **Ketua / Anggota A:** Bimo Satrio (`245150307111060`) — Kelas PID-C
- **Anggota B (Rekan 1):** `[Isi Nama Lengkap & NIM Rekan 1]`
- **Anggota C (Rekan 2):** `[Isi Nama Lengkap & NIM Rekan 2]`
- **Repositori GitHub:** [https://github.com/bimskuy1205/Tugas_Akhir_PID](https://github.com/bimskuy1205/Tugas_Akhir_PID)
- **Status Sistem:** **TERVERIFIKASI END-TO-END (12 Layanan Docker Compose Aktif, Unit Tests 10/10 OK, Backfill 7 Hari Terisi, Precision & Recall DQ 100,00%)**

---

## 1. Ringkasan Tanggung Jawab & File Pegangan Tiap Anggota

| Anggota | Tiket Utama (30 Poin) | File Program Python / SQL yang Dikuasai | Perintah Pengujian Utama |
| :--- | :--- | :--- | :--- |
| **Anggota A (Bimo Satrio)** | `T01`, `T02`, `T03`, `T10` | `docker-compose.yml`, `docker/*.Dockerfile`, `app/routes_data.py`, `app/domain.py`, `app/simulator.py`, `app/backfill.py`, `app/mqtt_to_kafka.py`, `app/kafka_to_mongo.py` | `docker compose up --build -d`<br>`docker compose ps`<br>`python -m unittest discover -s tests -v` |
| **Anggota B (Rekan 1)** | `T04`, `T05`, `T06`, `T11` | `mysql/init/01-master.sql`, `postgres/init/02-warehouse.sql`, `app/spark_stream.py`, `app/domain.py` (bagian signature & skor) | `curl http://localhost:5000/api/window-kpis`<br>`curl http://localhost:5000/api/signatures`<br>`curl http://localhost:5000/api/fuel-alerts`<br>`curl http://localhost:5000/api/driver-ranking` |
| **Anggota C (Rekan 2)** | `T07`, `T08`, `T09`, `T12` | `dags/fleet_daily.py`, `app/dashboard.py`, `laporan.md`, `slides.pdf`, `refleksi/*.md` | `curl http://localhost:5000/api/dq-summary`<br>`curl http://localhost:5000/api/warehouse-summary`<br>`curl http://localhost:5000/api/fuel-economy`<br>Buka `http://localhost:5000` & `http://localhost:8080` |

---

## 2. Alur Operasional Harian & Pemeriksaan Cepat

### 2.1 Menyalakan Seluruh Stack dari Nol
```powershell
Copy-Item .env.example .env -Force
docker compose up --build -d
docker compose ps
```

### 2.2 Memverifikasi Data Historis 7 Hari & Data Quality
Saat `docker compose up -d` berjalan, kontainer `backfill` otomatis mengisi 7 hari data historis (`146.720` event dasar + `1.408` pesan duplikat = `148.128` dokumen di MongoDB `raw_events`) dan memprosesnya melalui `load_fleet_day` ke *Star Schema* PostgreSQL (`142.499` baris `fact_telematics`, `140` baris `fact_trip`, `140` baris `fact_driver_daily`, `21` baris `fact_fuel_alerts`).

Untuk menjalankan ulang backfill 7 hari secara bersih (*force rebuild warehouse*):
```powershell
docker compose run --rm backfill python -m app.backfill --days 7 --force
```

### 2.3 Memverifikasi Kueri SQL Langsung di PostgreSQL Warehouse
```powershell
# 1. Cek jumlah baris seluruh tabel dimensi dan fakta Star Schema
docker exec pid4b-fleet-postgres-1 psql -U fleet_app -d fleet_warehouse -c "SELECT 'dim_vehicle' AS table_name, COUNT(*) FROM dim_vehicle UNION ALL SELECT 'dim_driver', COUNT(*) FROM dim_driver UNION ALL SELECT 'dim_route', COUNT(*) FROM dim_route UNION ALL SELECT 'dim_date', COUNT(*) FROM dim_date UNION ALL SELECT 'dim_location', COUNT(*) FROM dim_location UNION ALL SELECT 'fact_telematics', COUNT(*) FROM fact_telematics UNION ALL SELECT 'fact_trip', COUNT(*) FROM fact_trip UNION ALL SELECT 'fact_driving_events', COUNT(*) FROM fact_driving_events UNION ALL SELECT 'fact_fuel_alerts', COUNT(*) FROM fact_fuel_alerts UNION ALL SELECT 'fact_driver_daily', COUNT(*) FROM fact_driver_daily;"

# 2. Cek rekonsiliasi 4 aturan Data Quality (Injected vs Detected, TP, FP, FN, Precision, Recall)
docker exec pid4b-fleet-postgres-1 psql -U fleet_app -d fleet_warehouse -c "SELECT rule_name, SUM(injected_count) AS injected, SUM(detected_count) AS detected, SUM(true_positive_count) AS tp, SUM(false_positive_count) AS fp, SUM(false_negative_count) AS fn, ROUND(AVG(precision_pct)::numeric,2) AS precision_pct, ROUND(AVG(recall_pct)::numeric,2) AS recall_pct FROM dq_rule_metrics GROUP BY rule_name ORDER BY rule_name;"
```

### 2.4 Memicu DAG Airflow `fleet_daily` dari CLI / Web UI
Selain lewat antarmuka web di `http://localhost:8080`, DAG `fleet_daily` dapat dipicu atau diuji melalui CLI kontainer Airflow:
```powershell
docker exec pid4b-fleet-airflow-scheduler-1 airflow dags list
docker exec pid4b-fleet-airflow-scheduler-1 airflow dags unpause fleet_daily
```

### 2.5 Menghentikan Layanan vs Reset Volume
- **Hentikan layanan (data tetap tersimpan di volume):**
  ```powershell
  docker compose down
  ```
- **Hapus seluruh kontainer & volume database (reset bersih):**
  ```powershell
  docker compose down -v
  ```
