# Code Review Lintas Anggota — Proyek Akhir PID Topik 4B (Truk Logistik)

Dokumen ini mencatat hasil pelaksanaan tahap **5. Code Review** sesuai alur pengerjaan (`1. Grill with docs -> 2. To spec -> 3. To tickets -> 4. Implement -> 5. Code review -> 6. Retro`). Setiap anggota memeriksa komponen yang dikerjakan rekan timnya terhadap kontrak `spec.md`, kriteria penerimaan `TOPIK-4.md`, dan daftar periksa `RUBRIK.md`.

---

## 1. Matriks Penugasan Code Review Silang

| Reviewer | Tiket yang Direview | Pemilik Kode | Fokus Pemeriksaan | Status Akhir |
| :--- | :--- | :--- | :--- | :--- |
| **Anggota A (Bimo Satrio)** | `T05`, `T06`, `T08`, `T12` | Anggota B & C | Watermark Spark 120s, formula skor pengemudi, aturan alert BBM berhenti, jadwal DAG Airflow 01:00 WIB, kelengkapan laporan & paket akhir | **APPROVED (Verified)** |
| **Anggota B (Rekan 1)** | `T01`, `T03`, `T07`, `T09` | Anggota A & C | Healthcheck Docker Compose, manual ack MQTT-Kafka bridge, idempotensi MongoDB `(topic, partition, offset)`, rekonsiliasi 4 aturan DQ Pandas, peta dashboard Flask | **APPROVED (Verified)** |
| **Anggota C (Rekan 2)** | `T02`, `T04`, `T10`, `T11` | Anggota A & B | Determinisme seed simulator & 4 rute OSRM Jawa Timur, skema MySQL master & PostgreSQL Star Schema, uji integrasi end-to-end, konsistensi angka 3 temuan analitik | **APPROVED (Verified)** |

---

## 2. Temuan Code Review & Perbaikan yang Dilakukan

### CR-01 — Variabel `$SYS` pada Healthcheck Mosquitto di `docker-compose.yml` (Tiket T01)
- **Gejala:** Saat menjalankan `docker compose config`, muncul peringatan `The "SYS" variable is not set. Defaulting to a blank string`.
- **Akar Masalah:** Tanda `$` tunggal pada `"$SYS/broker/uptime"` diinterpretasikan oleh Docker Compose sebagai variabel environment host.
- **Perbaikan:** Mengubah string menjadi `"$$SYS/broker/uptime"` pada `docker-compose.yml` serta menambahkan penamaan image eksplisit (`pid4b-app:latest`, `pid4b-spark:latest`, `pid4b-airflow:latest`) agar layer image tidak dibangun berulang.
- **Verifikasi:** `docker compose config` berjalan bersih tanpa warning.

### CR-02 — Pra-unduh JAR Konektor Spark-Kafka untuk Keandalan Startup (Tiket T01 & T05)
- **Gejala:** Penggunaan `--packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.3` saat runtime `spark-submit` menyebabkan kontainer Spark harus mengunduh artefak Maven/Ivy dari internet setiap kali kontainer dibuat ulang.
- **Akar Masalah:** JAR konektor belum dibundel di dalam image `docker/spark.Dockerfile`.
- **Perbaikan:** Mengunduh ke-4 JAR konektor (`spark-sql-kafka-0-10_2.12-3.5.3.jar`, `spark-token-provider-kafka-0-10_2.12-3.5.3.jar`, `kafka-clients-3.4.1.jar`, `commons-pool2-2.11.1.jar`) langsung ke direktori `pyspark/jars` saat tahap `docker build`, serta membatasi heap JVM (`-Xmx384m`).
- **Verifikasi:** Kontainer `spark` langsung aktif dalam hitungan detik tanpa ketergantungan unduhan Maven saat runtime.

### CR-03 — Perhitungan Kendaraan Bergerak vs Berhenti Eksklusif di Window 1 & 15 Menit (Tiket T05)
- **Gejala:** Tabel `realtime_windows` awal hanya menyimpan `avg_speed_kmh` dan `event_count` per kendaraan tanpa status kecepatan terakhir di dalam window.
- **Akar Masalah:** Tanpa status kecepatan sampel terakhir (`max_by(speed_kmh, event_time)`), satu kendaraan yang sempat bergerak lalu berhenti di window 15 menit yang sama berisiko salah diklasifikasikan.
- **Perbaikan:** Menambahkan agregasi `max_by(col("speed_kmh"), col("event_time")).alias("last_speed_kmh")` pada `app/spark_stream.py`, menyimpan kolom `last_speed_kmh` di `realtime_windows`, dan menyediakan endpoint `/api/window-kpis` untuk menghitung `moving_vehicles` (`last_speed_kmh > 1.0`) serta `stopped_vehicles` (`<= 1.0`) secara eksklusif beserta status `provisional` vs `final` menurut watermark 120 detik.
- **Verifikasi:** Jumlah `moving_vehicles + stopped_vehicles` pada setiap window 1 menit dan 15 menit tepat sama dengan jumlah kendaraan aktif di window tersebut (20 truk).

### CR-04 — Deteksi Independen `gps_jump` dan `out_of_order` pada Batch ETL (Tiket T07)
- **Gejala:** Ketika satu event memiliki dua label gangguan sekaligus (`out_of_order` dan `gps_jump`), pengecekan `if elapsed < 0: continue` yang berdiri sendiri berisiko melewati pengecekan kecepatan implisit Haversine (`> 160 km/jam`).
- **Akar Masalah:** Urutan percabangan di `_process_chunk` (`dags/fleet_daily.py`) keluar lebih awal pada kondisi `elapsed < 0`.
- **Perbaikan:** Mengevaluasi `is_ooo = elapsed < 0` dan `is_jump = (distance_m / effective_dt * 3.6) > 160.0` secara independen sebelum mengarantina baris, serta menjaga agar sampel awal (`tick == 0`) dan window berhenti (`40..69`) memiliki baseline valid.
- **Verifikasi:** Rekonsiliasi `dq_rule_metrics` terhadap `injection-ledger.jsonl` mencapai Precision 100,0% dan Recall 100,0% untuk keempat aturan (`missing`, `duplicate`, `gps_jump`, `out_of_order`).

### CR-05 — Kelengkapan Tabel Star Schema (`dim_route`, `dim_time`, `fact_trip`, `fact_driver_daily`) (Tiket T04 & T08)
- **Gejala:** Skema awal belum menyertakan `dim_route`, `fact_trip`, dan tabel fisik `fact_driver_daily` yang disebut dalam `TOPIK-4.md` dan `spec.md`.
- **Perbaikan:** Menambahkan `dim_route`, view `dim_time`, tabel fakta `fact_trip`, tabel fakta `fact_driver_daily`, serta view alias `fact_driving_event` dan `fact_alert` pada `postgres/init/02-warehouse.sql`, lalu memperbarui `dags/fleet_daily.py` untuk mengisi seluruh tabel tersebut secara idempoten (`ON CONFLICT DO UPDATE`).
- **Verifikasi:** Seluruh tabel dimensi dan fakta terisi untuk 7 hari penuh dengan 0 orphan foreign key.
