# Proyek Akhir Pengolahan dan Integrasi Data (PID)
## Topik 4 Varian B — Fleet Telematics (Armada Truk Logistik)

Pipeline data siber-fisik *end-to-end* lokal berbasis **Docker Compose** yang memadukan seluruh sepuluh materi perkuliahan Pengolahan dan Integrasi Data (**MySQL, MongoDB, ETL-Pandas, Data Quality, Data Warehouse Star Schema, Apache Airflow, Batch & Stream Processing, Apache Kafka, IoT-Kafka/MQTT, dan Apache Spark Structured Streaming**) untuk memantau **20 truk logistik antarkota di empat koridor jalan nyata Jawa Timur** secara *real-time* sekaligus menganalisis performa historis **7 hari**.

- **Mata Kuliah / Kelas:** Pengolahan dan Integrasi Data (PID) — Kelas `PID-C`
- **Dosen Pengampu:** Achmad Basuki, S.T., M.MG., Ph.D. (FILKOM Universitas Brawijaya)
- **Topik & Varian:** Topik 4 Varian B (*Fleet Telematics — Truk Logistik*)
- **Repositori GitHub:** https://github.com/Bikzrtss/PID-C-4B
- **Laporan Akhir:** [`laporan.md`](laporan.md) *(sinkron 100% dengan [Google Docs `Laporan_PID_4B`](https://docs.google.com/document/d/1mz7Iasov4eKXpqwRDXq1nRCM-D9zu1yVoeIdOegcLec/edit?usp=drivesdk))*
- **Slide Presentasi:** [`slides.pdf`](slides.pdf) *(11 slide, diekspor langsung dari [Canva Editable](https://canva.link/wk9frjholfaf3w2))*
- **Cadangan Video Demo ($\le 5$ menit):** [`video-demo.link`](video-demo.link) → [Tonton Video Demonstrasi (Google Drive Publik)](https://drive.google.com/file/d/1uF2jUKDETWyOP1cbROQBGJbZTCF2GT4w/view?usp=sharing)
- **Live Preview Dashboard (Vercel):** https://tugas-akhir-pid.vercel.app *(snapshot terverifikasi warehouse 7 hari; sistem utama tetap berjalan 100% lokal via Docker Compose)*

---

## 1. Identitas Tim & Pembagian Peran (9 Tiket GitHub Issues `#1–#9`)

Pembagian tugas dan pelacakan kontribusi aktif dapat dilihat langsung pada [GitHub Issues `F01–F09`](https://github.com/Bikzrtss/PID-C-4B/issues) (masing-masing **30 poin / 33,33%**):

| No | Anggota & NIM | Akun GitHub | Peran Utama & Komponen Kode (`src/`) | Tiket GitHub | Refleksi Individu |
| :-: | :--- | :--- | :--- | :--- | :--- |
| 1 | **Bimo Satrio**<br>`245150307111060` | `@Bikzrtss` | Infrastruktur Docker Compose (14 layanan), Simulator 20 truk, MQTT–Kafka–MongoDB (`src/app/simulator.py`, `domain.py`, `routes_data.py`, `backfill.py`, `mqtt_to_kafka.py`, `kafka_to_mongo.py`), Dashboard Flask & 22 Tests (`src/app/dashboard.py`, `tests/`), serta `laporan.md` | `#1 (F01)`<br>`#2 (F02)`<br>`#9 (F09)` | [`245150307111060_BimoSatrio.md`](refleksi/245150307111060_BimoSatrio.md) |
| 2 | **Shelly Pasaribu**<br>`245150300111044` | `@shellyayanoya` | Master Data MySQL 8 (`src/sql/mysql/`), Star Schema PostgreSQL 16 (`src/sql/postgres/`), Spark Structured Streaming (`src/app/spark_stream.py`), & `slides.pdf` | `#4 (F04)`<br>`#5 (F05)`<br>`#6 (F06)` | [`245150300111044_ShellyPasaribu.md`](refleksi/245150300111044_ShellyPasaribu.md) |
| 3 | **Vico Andhika Pratama**<br>`245150307111034` | `@vychoophy` | Batch ETL Pandas & 4 Aturan Data Quality (100%), Airflow DAG `fleet_daily` (`src/dags/fleet_daily.py`), serta Rekaman Video Demo & `video-demo.link` | `#3 (F03)`<br>`#7 (F07)`<br>`#8 (F08)` | [`245150307111034_VicoAndhikaPratama.md`](refleksi/245150307111034_VicoAndhikaPratama.md) |

---

## 2. Arsitektur Pipeline End-to-End (14 Layanan Docker Compose)

```text
Simulator Python (20 Truk · 1 Hz · 4 Koridor Jawa Timur OSRM)
   └──MQTT (QoS 1)──▶ Mosquitto ──▶ Bridge (Manual ACK) ──▶ Kafka (telematics.raw)
                                                               │
                       ┌───────────────────────────────────────┴──────────────────┐
                       ▼                                                          ▼
         Spark Structured Streaming (120s Watermark)                   MongoDB (raw_events)
         ├─ Window 1m & 15m (realtime_windows)                                    │
         ├─ Driving Signatures (realtime_signatures)                              ▼
         └─ Fuel Drop Alert (realtime_fuel_alerts)      MySQL (Master) ──▶ Airflow DAG (fleet_daily)
                       │                                                   [ETL Pandas + 4 Aturan DQ]
                       ▼                                                          │
                  PostgreSQL 16 (Realtime Sink + Star Schema 5 Dimensi, 5 Fakta) ◄┘
                                              │
                                              ▼
                     Dashboard Flask (http://localhost:5000 · 13 API + Peta SVG Offline)
```

![Diagram Arsitektur Pipeline End-to-End Topik 4B](docs/arsitektur.png)

---

## 3. Struktur Repositori (Sesuai Spesifikasi LMS PID)

```text
PID-C-4B/
├── docker-compose.yml                  # Menyalakan 14 layanan (12 persisten + 2 one-shot) langsung dengan `docker compose up`
├── .env.example                        # Template kredensial lokal aman (tidak ada .env / password pribadi di-commit)
├── requirements.txt                    # Dependensi Python layanan inti
├── README.md                           # Panduan lengkap menjalankan sistem dari nol (berkas ini)
├── laporan.md                          # Laporan akhir 12 bab (arsitektur, skema pesan, star schema, DQ, signature, 3 temuan, AI)
├── slides.pdf                          # Materi presentasi 11 slide (ekspor PDF dari Canva)
├── video-demo.link                     # Tautan video demo <= 5 menit (Google Drive publik — siap diputar dosen)
├── demo_individu.cmd                   # Skrip verifikasi 6 tahap 1-klik untuk Windows PowerShell 5.1 / CMD (bebas ExecutionPolicy)
├── vercel.json                         # Konfigurasi preview live statis di Vercel (outputDirectory: public)
├── refleksi/                           # Refleksi individu 1 berkas per anggota (NIM_Nama.md)
│   ├── 245150307111060_BimoSatrio.md
│   ├── 245150300111044_ShellyPasaribu.md
│   └── 245150307111034_VicoAndhikaPratama.md
├── src/                                # Seluruh kode sumber aplikasi, DAG, SQL, broker, & Dockerfile
│   ├── app/
│   │   ├── routes_data.py              # 4 koridor jalan nyata Jawa Timur (OSRM) + 20 truk & 20 sopir
│   │   ├── domain.py                   # Kontrak event JSON deterministik, injeksi 4 data kotor, skor pengemudi, & BBM
│   │   ├── simulator.py                # Publisher live 20 truk @ 1 Hz ke MQTT Broker
│   │   ├── backfill.py                 # Pembangkit data historis 7 hari (148.128 raw event) & load warehouse otomatis
│   │   ├── mqtt_to_kafka.py            # Bridge MQTT → Kafka dengan manual ACK
│   │   ├── kafka_to_mongo.py           # Consumer Kafka → MongoDB (raw_events & raw_invalid, idempoten)
│   │   ├── spark_stream.py             # PySpark 3.5.3 Structured Streaming (window 1m/15m, signature, alert BBM)
│   │   └── dashboard.py                # Server Web Flask & 13 endpoint API/health + halaman utama HTML (/)
│   ├── dags/
│   │   └── fleet_daily.py              # Airflow DAG (01:00 WIB) + ETL Pandas per chunk (5.000) + 4 aturan DQ
│   ├── sql/
│   │   ├── mysql/init/01-master.sql    # 5 tabel Master Data MySQL 8.0
│   │   └── postgres/init/
│   │       ├── 01-create-airflow.sql   # Database metadata Apache Airflow
│   │       └── 02-warehouse.sql        # Star Schema (5 dimensi, 5 fakta, 2 view analitik, 3 tabel audit DQ)
│   ├── mosquitto/mosquitto.conf        # Konfigurasi Eclipse Mosquitto (port 1883)
│   └── docker/
│       ├── app.Dockerfile              # Image Python 3.11 (simulator, bridge, raw-writer, backfill, dashboard, & tests)
│       ├── spark.Dockerfile            # Image PySpark 3.5.3 + OpenJDK 17 + Kafka connector JAR offline-safe
│       └── airflow.Dockerfile          # Image Apache Airflow 2.10.5 + Pandas + driver DB
├── tests/                              # Bonus +5: 22 pengujian otomatis (0 gagal, 0 skip)
│   ├── test_domain.py                  # 10 unit & acceptance tests domain
│   └── test_etl_and_api.py             # 12 test kontrak ETL, 4 aturan DQ, Docker 14 layanan, 13 API, & snapshot
├── scripts/
│   ├── run_demo_vscode.sh              # Skrip verifikasi 6 tahap 1-klik untuk Terminal VS Code (Bash / WSL / DevContainer)
│   └── export_vercel_snapshot.py       # Eksportir snapshot warehouse lokal ke folder public/
├── docs/                               # Gambar arsitektur/skema/bukti yang direferensikan laporan.md + log bukti
│   ├── arsitektur.png
│   ├── star-schema.png
│   ├── dashboard-live.png
│   ├── verifikasi-pipeline.png
│   ├── vscode-demo-stages.png
│   └── evidence/run_20261204T192423Z_0aba403.log
└── public/                             # Aset statis & snapshot JSON untuk live showcase Vercel
```

---

## 4. Cara Menjalankan Sistem dari Nol

### Prasyarat
- **Docker Desktop** terpasang dan aktif (*Docker Engine running*), minimal **2,5 GB RAM** (disarankan 4 GB).
- Port lokal bebas konflik: `5000` (Dashboard), `8080` (Airflow), `1883` (MQTT), `9092` (Kafka), `27018` (MongoDB), `3307` (MySQL), `5433` (PostgreSQL).
- Tidak perlu menginstal Python, Spark, Airflow, atau klien database di komputer penguji.

### Opsi 1 — Cara Standar LMS (Langsung `docker compose up`)
`docker-compose.yml` otomatis membaca nilai default lokal aman dari `.env.example` sehingga berjalan langsung tanpa perlu menyalin `.env` secara manual (opsional: salin `.env.example` ke `.env` jika ingin mengganti kata sandi lokal):

```bash
git clone https://github.com/Bikzrtss/PID-C-4B.git
cd PID-C-4B
docker compose up -d --build
docker compose ps -a
```

*(Tunggu hingga 12 layanan persisten berstatus `Up` / `healthy`, sementara 2 job inisialisasi `backfill` dan `airflow-init` tuntas dengan status `Exited (0)`.)*

### Opsi 2 — Verifikasi Otomatis 6 Tahap 1-Klik di Windows PowerShell 5.1 / CMD
Bebas blokir *ExecutionPolicy* Windows dan tanpa hak Administrator (pastikan tidak berada di `C:\WINDOWS\system32`):

```powershell
cd "$HOME\Documents"
git clone https://github.com/Bikzrtss/PID-C-4B.git
cd PID-C-4B
.\demo_individu.cmd
```

*(Tambahkan `--rebuild` jika ingin membangun ulang 3 image Docker dari nol, atau `--no-browser` untuk mode terminal saja.)*

### Opsi 3 — Verifikasi Otomatis 6 Tahap 1-Klik di Terminal VS Code (Git Bash / WSL / Linux / macOS)

```bash
cd ~/Documents
git clone https://github.com/Bikzrtss/PID-C-4B.git
cd PID-C-4B
bash scripts/run_demo_vscode.sh
```

---

## 5. Verifikasi Komponen & Antarmuka Web

### Antarmuka Web Lokal
- **Dashboard Fleet Command Center:** http://localhost:5000
- **API Health & Ringkasan JSON:** http://localhost:5000/api/health · http://localhost:5000/api/dq-summary · http://localhost:5000/api/summary
- **Apache Airflow UI:** http://localhost:8080 *(Username: `admin`, Password: `admin`)*
- **Live Showcase Publik (Vercel):** https://tugas-akhir-pid.vercel.app

### Perintah Uji Cepat (Berjalan Identik di PowerShell & Bash)

```bash
# 1. Jalankan 22 pengujian otomatis di dalam container (Target: Ran 22 tests — OK, 0 skip)
docker compose exec -T dashboard python -m unittest discover -s tests -v

# 2. Verifikasi arsip mentah MongoDB (raw_events & raw_invalid)
docker compose exec -T mongo mongosh "mongodb://fleet_app:change-me-mongo-locally@127.0.0.1:27017/fleet?authSource=admin&serverSelectionTimeoutMS=30000" --quiet --eval "printjson({raw_events: db.raw_events.estimatedDocumentCount(), raw_invalid: db.raw_invalid.estimatedDocumentCount()})"

# 3. Verifikasi 5 tabel master MySQL 8.0
docker compose exec -T -e MYSQL_PWD=change-me-locally mysql mysql -ufleet_app fleet -e "SELECT (SELECT COUNT(*) FROM vehicles) AS vehicles, (SELECT COUNT(*) FROM drivers) AS drivers, (SELECT COUNT(*) FROM routes) AS routes, (SELECT COUNT(*) FROM driver_assignments) AS assignments, (SELECT COUNT(*) FROM thresholds) AS thresholds;"

# 4. Verifikasi Spark Streaming (window 1m/15m, signatures, alert BBM)
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT window_minutes, COUNT(*) AS rows, ROUND(AVG(avg_speed_kmh)::numeric, 2) AS avg_kmh FROM realtime_windows GROUP BY window_minutes ORDER BY window_minutes;"
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT signature_type, COUNT(*) AS total FROM realtime_signatures GROUP BY signature_type ORDER BY total DESC;"

# 5. Verifikasi Rekonsiliasi 4 Aturan Data Quality (Target: 7.055/7.055, FP=0, FN=0, 100%)
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "WITH latest_runs AS (SELECT DISTINCT ON (interval_start) run_id FROM dq_runs ORDER BY interval_start, completed_at DESC) SELECT m.rule_name, SUM(m.injected_count) AS injected, SUM(m.detected_count) AS detected, SUM(m.true_positive_count) AS tp, SUM(m.false_positive_count) AS fp, SUM(m.false_negative_count) AS fn, ROUND((100.0 * SUM(m.true_positive_count) / NULLIF(SUM(m.detected_count), 0))::numeric, 2) AS precision_pct, ROUND((100.0 * SUM(m.true_positive_count) / NULLIF(SUM(m.injected_count), 0))::numeric, 2) AS recall_pct FROM dq_rule_metrics m JOIN latest_runs lr USING (run_id) GROUP BY m.rule_name ORDER BY m.rule_name;"

# 6. Verifikasi Star Schema 7 Hari (7 hari × 20 truk = 140 baris fact_driver_daily)
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT COUNT(DISTINCT date_key) AS days, COUNT(*) AS driver_daily_rows FROM fact_driver_daily;"
```

### Menghentikan atau Mereset Sistem
```bash
docker compose stop       # Hentikan sementara (data 7 hari tetap aman)
docker compose start      # Nyalakan kembali dengan cepat (< 15 detik)
docker compose down -v    # Reset bersih seluruh database & volume untuk uji ulang dari nol
```

---

## 6. Ringkasan Capaian Rubrik Penilaian (100 Poin + Bonus Maks. +5)

| Komponen Rubrik | Bobot | Status & Bukti Terverifikasi |
| :--- | :---: | :--- |
| **Progres Milestone (W1, W3, W5)** | 25 | Milestone W1–W6 lengkap beserta bukti eksekusi nyata |
| **Sistem Final — Core Stack & Skala** | 25 | 14 layanan via `docker compose up`, 20 truk @ 1 Hz, backfill 7 hari (`148.128` raw → `142.499` valid), 4 aturan DQ **100,00% Precision & Recall** |
| **Sistem Final — Tantangan Signature** | 10 | *Harsh braking/accel/overspeed*, skor 0–100 (`DRV-007` 100,00 s/d `DRV-020` 53,12), & 21 episode alert penurunan BBM `> 10%` saat berhenti |
| **Sistem Final — Reprodusibilitas** | 5 | 100% lokal (steady-state `~1,57 GiB` RAM), jalan langsung tanpa salin `.env`, bebas API peta berbayar |
| **Laporan + Presentasi & Video Demo** | 20 | `laporan.md` (12 bab + AI disclosure), `slides.pdf` (11 slide Canva), & `video-demo.link` (`<= 5 menit`) |
| **Kontribusi Individu** | 15 | 9 GitHub Issues aktif (`#1–#9`, 30 pt/anggota) & 3 berkas `refleksi/NIM_Nama.md` |
| **Bonus Opsional** | +5 | **22/22 pengujian otomatis lulus** (`tests/`, 0 skip), skrip uji 6 tahap 1-klik, & live preview Vercel |
