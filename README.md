# Proyek Akhir Pengolahan dan Integrasi Data (PID) — Topik 4 Varian B: Fleet Telematics (Truk Logistik)

Sistem *pipeline* data siber-fisik *end-to-end* untuk pemantauan *real-time* 20 armada truk logistik antarkota di 4 koridor jalan utama Jawa Timur, deteksi perilaku mengemudi berisiko (*harsh braking*, *harsh acceleration*, *overspeed*), perhitungan skor perilaku pengemudi harian & 7 hari, deteksi dugaan kehilangan/pencurian BBM saat berhenti (`> 10%` dalam `<= 5 menit`), pembersihan & rekonsiliasi 4 jenis data kotor (*missing*, *duplicate*, *gps_jump*, *out_of_order*), serta pergudangan data historis 7 hari pada *Star Schema Data Warehouse*.

- **Mata Kuliah:** Pengolahan dan Integrasi Data (PID) — Kelas C
- **Topik & Varian:** Topik 4 Varian B (*Fleet Telematics — Truk Logistik*)
- **Repositori GitHub:** [https://github.com/bimskuy1205/Tugas_Akhir_PID](https://github.com/bimskuy1205/Tugas_Akhir_PID)
- **Status Sistem:** **TERVERIFIKASI END-TO-END (12 Layanan Docker Compose Aktif, Unit & Acceptance Tests 10/10 OK, Backfill 7 Hari Terisi, Precision & Recall Data Quality 100,00%)**

---

## 1. Tim Pengembang & Pembagian Komponen (30 Poin / Anggota)

| Anggota | Identitas | Peran Utama | Tiket yang Dimiliki | Tiket yang Direview |
| :--- | :--- | :--- | :--- | :--- |
| **Anggota A** | **Bimo Satrio** (`245150307111060`) | Infrastruktur Docker Compose, Simulator 20 Truk (4 Rute OSRM Jawa Timur), Ingestion MQTT–Kafka–MongoDB, & Reprodusibilitas End-to-End | `T01`, `T02`, `T03`, `T10` (30 poin) | `T05`, `T06`, `T08`, `T12` |
| **Anggota B** | **Rekan 1** *(isi Nama & NIM)* | Master Data MySQL, Desain Star Schema PostgreSQL, Spark Structured Streaming (Window 1 & 15 Menit), Deteksi Signature (Harsh & BBM), & Analisis SQL 7 Hari | `T04`, `T05`, `T06`, `T11` (30 poin) | `T01`, `T03`, `T07`, `T09` |
| **Anggota C** | **Rekan 2** *(isi Nama & NIM)* | Batch ETL Pandas Per-Chunk, Audit & Rekonsiliasi Data Quality (4 Aturan), Orkestrasi Airflow DAG `fleet_daily`, Dashboard Flask Command Center, & Paket Akhir | `T07`, `T08`, `T09`, `T12` (30 poin) | `T02`, `T04`, `T10`, `T11` |

---

## 2. Arsitektur End-to-End (10 Materi PID dalam 12 Layanan Docker Compose)

![Arsitektur Pipeline End-to-End](docs/arsitektur.png)

```mermaid
flowchart LR
  S["Simulator Python\n(20 Truk · 1 Hz · 4 Rute OSRM)"] -->|MQTT QoS 1| M["Eclipse Mosquitto\n(:1883)"]
  M -->|Manual ACK| B["MQTT-Kafka Bridge\n(app.mqtt_to_kafka)"]
  B -->|Key: device_id| K["Apache Kafka KRaft\n(telematics.raw :9092)"]
  K -->|Consumer Group| R["Raw Writer\n(app.kafka_to_mongo)"]
  R -->|Unique Offset| G[("MongoDB 7.0\nraw_events & raw_invalid")]
  K -->|Watermark 120s| P["Spark Structured Streaming\n(app.spark_stream)"]
  P -->|Batch UPSERT| X[("PostgreSQL 16\nRealtime Sink (:5433)")]
  Y[("MySQL 8.0 Master\nvehicles, drivers, routes (:3307)")] --> E["Airflow DAG fleet_daily\n+ Pandas Chunked ETL/DQ (:8080)"]
  G --> E
  X --> E
  E -->|Idempotent Load| W[("PostgreSQL 16\nStar Schema Warehouse")]
  W --> D["Flask Command Center\n(http://localhost:5000)"]
  X --> D
```

---

## 3. Cara Menjalankan Sistem dari Nol (*Clean Clone Reproducibility*)

Seluruh sistem berjalan **100% lokal dengan Docker Compose** tanpa layanan cloud berbayar, tanpa API peta berbayar, dan dapat dijalankan ulang di komputer dosen maupun anggota tim.

### Prasyarat
- **Docker Desktop** (atau Docker Engine + Compose v2) aktif.
- Alokasi sumber daya minimum yang terukur: **RAM Docker $\ge 2,2\text{ GB}$** (disarankan $3\text{–}4\text{ GB}$), ruang disk bebas $\ge 4\text{ GB}$.
- Port lokal yang digunakan: `5000` (Dashboard Flask), `8080` (Airflow Webserver), `1883` (Mosquitto MQTT), `9092` (Kafka KRaft), `27018` (MongoDB), `3307` (MySQL Master), `5433` (PostgreSQL Warehouse).

### Langkah Cepat (1 Blok Perintah)

#### Di Windows PowerShell:
```powershell
Copy-Item .env.example .env -Force
docker compose up --build -d
docker compose ps
```

#### Di Linux / macOS / Git Bash / WSL:
```bash
cp .env.example .env
docker compose up --build -d
docker compose ps
```

### Apa yang Terjadi Secara Otomatis Saat `docker compose up --build -d`?
1. **Inisialisasi Database & Broker (`mqtt`, `kafka`, `mongo`, `mysql`, `postgres`):**
   - MySQL otomatis memuat `mysql/init/01-master.sql` (20 truk `TRK-001`..`TRK-020`, 20 pengemudi `DRV-001`..`DRV-020`, 4 rute jalan nyata OSRM Jawa Timur, penugasan pengemudi, dan ambang aturan).
   - PostgreSQL otomatis membuat database `airflow` dan `fleet_warehouse` beserta seluruh tabel *real-time*, 5 tabel dimensi, 5 tabel fakta/view *Star Schema*, dan 3 tabel audit kualitas data (`postgres/init/02-warehouse.sql`).
2. **Seeding & Backfill Otomatis 7 Hari (`backfill`):**
   - Kontainer `backfill` (`python -m app.backfill --days 7`) otomatis membangkitkan data historis 7 hari penuh (`146.720` event dasar + `1.408` pesan duplikat = `148.128` dokumen raw di MongoDB `raw_events`), mencatat *ground-truth* injeksi di `/data/injection-ledger.jsonl`, dan menjalankan pipeline Batch ETL Pandas (`load_fleet_day`) untuk ke-7 tanggal tersebut ke *Star Schema* PostgreSQL.
3. **Aliran Real-Time Streaming (`mqtt-bridge`, `raw-writer`, `simulator`, `spark`, `dashboard`):**
   - `simulator` mengirimkan telemetri 20 truk secara kontinu (1 pesan/detik/truk = 20 pesan/detik) ke MQTT.
   - `mqtt-bridge` meneruskan pesan ke Kafka topic `telematics.raw` dengan *manual acknowledgment*.
   - `raw-writer` mengarsipkan pesan ke MongoDB `raw_events` (dan `raw_invalid` bila format JSON rusak).
   - `spark` menjalankan *Spark Structured Streaming* (watermark 120 detik, tumbling window 1 & 15 menit, deteksi *harsh braking/acceleration/overspeed*, serta *state machine* deteksi kehilangan BBM $> 10\%$ saat berhenti $\le 5$ menit).
4. **Orkestrasi & UI (`airflow-init`, `airflow-scheduler`, `airflow-webserver`, `dashboard`):**
   - **Dashboard Flask Command Center:** buka [http://localhost:5000](http://localhost:5000)
   - **Apache Airflow Webserver:** buka [http://localhost:8080](http://localhost:8080) (Username & Password sesuai `.env`, default: `admin` / `change-me-airflow-locally`).

---

## 4. Perintah Pengujian, Verifikasi, Stop, & Reset

### A. Menjalankan Unit & Acceptance Tests (TDD)
```bash
python -m unittest discover -s tests -v
```
*(Seluruh 10 pengujian kontrak skema, determinisme seed, batas ketat signature `-3.5 / 3.0 / 90.0`, rumus skor pengemudi `A06`, dua mode penyebut penurunan BBM `A07`, dan geometri koridor Jawa Timur lulus 100% — `Ran 10 tests — OK`).*

### B. Memeriksa Kesehatan API & Data Warehouse
```bash
curl http://localhost:5000/healthz
curl http://localhost:5000/api/window-kpis
curl http://localhost:5000/api/driver-ranking
curl http://localhost:5000/api/fuel-economy
curl http://localhost:5000/api/dq-summary
```

### C. Menjalankan Ulang Backfill 7 Hari Secara Manual
```bash
docker compose run --rm backfill python -m app.backfill --days 7 --force
```

### D. Menghentikan Sistem vs Reset Volume Data
- **Menghentikan layanan tanpa menghapus data database:**
  ```bash
  docker compose down
  ```
- **Reset bersih seluruh volume/database (menghapus seluruh data untuk uji *clean boot* dari awal):**
  ```bash
  docker compose down -v
  ```

---

## 5. Struktur Direktori Repositori

```text
Tugas_Akhir_PID/
├── docker-compose.yml                  # Orkestrasi 12 layanan lokal (tanpa cloud berbayar)
├── .env.example                        # Template konfigurasi & kredensial lokal
├── requirements.txt                    # Dependensi Python layanan inti
├── README.md                           # Panduan utama menjalankan sistem dari nol
├── laporan.md                          # Laporan akhir lengkap (15 bab + kode + screenshot + analisis)
├── spec.md                             # Spesifikasi teknis hasil tahap /to-specs
├── slides.pdf                          # Slide presentasi kelompok (10 halaman 16:9)
├── video-demo.link                     # Tautan video demo Unlisted (maksimal 5 menit)
├── AGENT.md & AGENTS.md                # Pedoman kerja agen & aturan kontrak tim
├── app/
│   ├── routes_data.py                  # Geometri jalan nyata OSRM 4 koridor Jawa Timur & master 20 truk
│   ├── domain.py                       # Generator event deterministik, injeksi 4 data kotor, & rumus signature
│   ├── simulator.py                    # Publisher MQTT QoS 1 live (20 truk @ 1 Hz) + manifest JSON
│   ├── backfill.py                     # Generator backfill 7 hari & pemanggilan batch ETL otomatis
│   ├── mqtt_to_kafka.py                # Bridge MQTT -> Kafka telematics.raw dengan manual ACK
│   ├── kafka_to_mongo.py               # Consumer Kafka -> MongoDB raw_events & raw_invalid idempoten
│   ├── spark_stream.py                 # Spark Structured Streaming (window 1m/15m, signature, state BBM)
│   └── dashboard.py                    # Flask Command Center (peta koridor SVG lokal, KPI live, & 7d warehouse)
├── dags/
│   └── fleet_daily.py                  # Airflow DAG (01:00 WIB) & Pandas Chunked ETL + 4-Rule Data Quality
├── mysql/init/
│   └── 01-master.sql                   # DDL & seed MySQL (vehicles, drivers, routes, assignments, thresholds)
├── postgres/init/
│   ├── 01-create-airflow.sql           # Pembuatan database metadata Airflow terpisah
│   └── 02-warehouse.sql                # DDL Star Schema (5 dimensi, 5 fakta/view, tabel realtime & audit DQ)
├── docker/
│   ├── app.Dockerfile                  # Image layanan Python (simulator, bridge, raw-writer, backfill, dashboard)
│   ├── spark.Dockerfile                # Image PySpark 3.5.3 + OpenJDK 17 + pre-bundled Kafka connector JARs
│   └── airflow.Dockerfile              # Image Apache Airflow 2.10.5 + Pandas + PyMongo + PyMySQL + Psycopg2
├── tests/
│   └── test_domain.py                  # 10 unit & acceptance tests (kontrak JSON, DQ, signature A06 & A07)
├── tickets/
│   ├── README.md                       # Matriks 12 tiket implementasi (30 poin/anggota) & alur TDD
│   └── T01..T12-*.md                   # Rincian spesifikasi, acceptance criteria, & status verifikasi T01-T12
├── refleksi/
│   ├── 245150307111060_Bimo_Satrio.md  # Refleksi individu Anggota A (Bimo Satrio)
│   ├── NIM_Anggota_B_Rekan_1.md        # Refleksi individu Anggota B (Rekan 1)
│   └── NIM_Anggota_C_Rekan_2.md        # Refleksi individu Anggota C (Rekan 2)
├── docs/
│   ├── arsitektur.png                  # Diagram arsitektur pipeline end-to-end
│   ├── star-schema.png                 # Diagram relasi Star Schema Data Warehouse
│   ├── dashboard-live.png              # Tangkapan layar visualisasi Dashboard Flask Command Center
│   ├── verifikasi-pipeline.png         # Tangkapan layar bukti verifikasi Docker Compose, DQ, & Ranking 7 Hari
│   ├── grill-with-docs.md              # Catatan keputusan tahap 1 (/grill-with-docs)
│   ├── code-review.md                  # Catatan temuan & perbaikan tahap 5 (/code-review)
│   ├── retro.md                        # Catatan retrospektif tim tahap 6 (/retro)
│   ├── panduan-pelaksanaan.md          # Buku panduan lengkap pelaksanaan, uji, presentasi, & demo
│   ├── panduan-operasional-tim.md      # Panduan operasional langkah demi langkah untuk 3 anggota
│   ├── panduan-eksekusi-3-kondisi.md   # Panduan eksekusi mandiri & kolaborasi Git bertiga
│   ├── progres-mingguan.md             # Jadwal dan laporan progres mingguan (W1, W3, W5, W6)
│   └── template-progres-dosen.md       # Naskah siap pakai laporan progres mingguan ke dosen
└── deliverables/
    ├── Laporan_PID_4B.docx             # Laporan Akhir Lengkap dalam format Microsoft Word (.docx)
    ├── Panduan_PID_4B.docx             # Buku Panduan Lengkap Tim, Pengujian, & Naskah Demo (.docx)
    ├── Panduan_Operasional_PID_4B.docx # Panduan Operasional Teknis 3 Anggota (.docx)
    ├── Panduan_Eksekusi_3_Kondisi_PID_4B.docx # Panduan Eksekusi & Verifikasi 0 Error (.docx)
    └── Template_Progres_Dosen_PID_4B.docx     # Naskah Laporan Progres Mingguan ke Dosen (.docx)
```
