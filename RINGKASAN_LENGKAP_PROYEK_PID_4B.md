# Ringkasan Menyeluruh Proyek Akhir Pengolahan dan Integrasi Data (PID)
## Topik 4 Varian B — Fleet Telematics (Armada Truk Logistik Antarkota)

Dokumen ini merupakan kompilasi menyeluruh dari seluruh hasil perancangan, implementasi kode, pengujian *end-to-end*, perbaikan teknis, panduan operasional individu dan kelompok, dokumen per milestone (W1, W3, W5, W6), laporan akhir akademis, serta seluruh tautan resmi proyek.

---

## 1. Tautan Resmi Proyek (GitHub, Vercel, Google Drive, & ZIP)

| Sumber / Artefak | Tautan / Lokasi Resmi |
| :--- | :--- |
| **Repositori GitHub Utama** | https://github.com/bimskuy1205/Tugas_Akhir_PID |
| **Git Clone URL** | `https://github.com/bimskuy1205/Tugas_Akhir_PID.git` |
| **Live Showcase Dashboard (Vercel)** | https://tugas-akhir-pid.vercel.app |
| **Vercel Healthcheck & Summary API** | https://tugas-akhir-pid.vercel.app/api/health · https://tugas-akhir-pid.vercel.app/api/summary |
| **Folder Google Drive `TugasAkhir_PID`** | https://drive.google.com/drive/folders/1V7hmypjK8nAkBmsBENrbIMU1xSFPih9O |
| **Google Docs — Laporan Akhir Aktif (`1BhC241...`)** | https://docs.google.com/document/d/1BhC241BjbnZ7QHqWgdMYxhLSkSoNUsGl9L9LFUN9F-0/edit |
| **Google Docs — Salinan `Laporan_PID_4B` (`TugasAkhir_PID`)** | https://docs.google.com/document/d/1mz7Iasov4eKXpqwRDXq1nRCM-D9zu1yVoeIdOegcLec/edit |
| **Audit Final, Simulasi Rubrik, & Checklist (`AUDIT_FINAL_PID_4B.md`)** | https://github.com/bimskuy1205/Tugas_Akhir_PID/blob/main/AUDIT_FINAL_PID_4B.md |
| **Skrip 9 GitHub Issues (`F01–F09` untuk 3 Anggota)** | https://github.com/bimskuy1205/Tugas_Akhir_PID/blob/main/buat_tiket_pid_4b.sh |
| **Skrip Demo Terminal VS Code (Git Bash / WSL)** | https://github.com/bimskuy1205/Tugas_Akhir_PID/blob/main/scripts/run_demo_vscode.sh |
| **Google Docs — Milestone W1 (Proposal)** | https://docs.google.com/document/d/1kGE-W6zcwsp1YtoPEHz5mhqGlw9p7_5wSP2CA0ymtPo/edit |
| **Google Docs — Milestone W3 (Checkpoint 1)** | https://docs.google.com/document/d/14h6Vztxg0J4-Kp6ZKOuBo5AFrN314faJj0BEwCZAa0Y/edit |
| **Google Docs — Milestone W5 (Checkpoint 2)** | https://docs.google.com/document/d/1iU2OIlY5Ys-f5BL4EgtlsQ0xzEttThQEbfnLBkD7YCo/edit |
| **Google Docs — Milestone W6 (Final & Refleksi)** | https://docs.google.com/document/d/1C18aO7vrVUGvM21nQSorE8wQJRcojB6iR2nfQXTX7Ms/edit |
| **Google Docs — Buku Panduan Tim (`Panduan_PID_4B`)** | https://docs.google.com/document/d/1kyKHFFF4z1hpM09OMM2awa5I_O7znAJEgn7ZdmFeK2c/edit |
| **Tambah Kolaborator GitHub (`@shellyayanoya`)** | https://github.com/bimskuy1205/Tugas_Akhir_PID/settings/access |
| **Arsip ZIP Full Lokal** | `C:\Users\ASUS\Documents\PID\Proyek_Akhir_PID_4B_FINAL.zip` |

> **Catatan Kepatuhan Ketentuan Umum:** Sistem utama berjalan **100% lokal di atas Docker Compose tanpa layanan cloud berbayar** (`http://localhost:5000` & `http://localhost:8080`) dan dapat direproduksi penuh di komputer dosen. URL **Vercel** (`https://tugas-akhir-pid.vercel.app`) adalah *live showcase* publik berbasis *snapshot* terverifikasi 7 hari untuk kemudahan pratinjau dari perangkat mana saja.

---

## 2. Penjelasan Sederhana: Proyek Ini Membuat Apa & Mengapa?

Bayangkan sebuah **perusahaan ekspedisi di Surabaya** yang mengoperasikan **20 truk logistik** menuju Malang, Probolinggo, Jombang, dan Tuban. Manajemen memerlukan satu ruang kendali digital yang menjawab dua kebutuhan sekaligus:

1. **Pemantauan Seketika (*Real-Time / Jalur Cepat*):**
   * Di mana lokasi ke-20 truk saat ini dan berapa kecepatannya?
   * Siapa pengemudi yang baru saja mengerem mendadak (*harsh braking* `< -3,5 m/s²`), tancap gas kasar (*harsh acceleration* `> 3,0 m/s²`), atau mengebut (*overspeed* `> 90,0 km/jam`)?
   * Truk mana yang sedang parkir (`<= 1 km/jam`, perpindahan `<= 30 m`) tetapi tangki BBM-nya tiba-tiba berkurang lebih dari `10%` dalam `<= 5 menit` (indikasi kebocoran atau pencurian BBM)?
2. **Evaluasi Mingguan (*Historis 7 Hari / Jalur Batch*):**
   * Dari 20 pengemudi selama 7 hari terakhir, siapa yang paling disiplin (skor `100,00`) dan siapa yang paling berisiko (skor `53,12`)?
   * Berapa efisiensi bahan bakar murni (`km/L`) setiap truk tanpa terdistorsi oleh kejadian kehilangan BBM saat parkir?
   * Bagaimana membersihkan empat jenis gangguan sensor dunia nyata (*missing*, *duplicate*, *gps_jump*, dan *out_of_order*) secara otomatis sebelum data masuk laporan manajemen?

### Peran Sepuluh Teknologi PID dalam Satu Aliran Terpadu
* **Simulator Python (`app/simulator.py`, `app/domain.py`)**: Pengganti GPS & CAN-bus fisik bagi 20 truk (1 pesan/detik/truk = 20 pesan/detik) di 4 koridor jalan nyata Jawa Timur (OSRM/OpenStreetMap) + penyisip 4 jenis data kotor terkontrol.
* **Eclipse Mosquitto (`MQTT :1883`)**: Broker pesan ringan khusus perangkat IoT (QoS 1).
* **MQTT-to-Kafka Bridge (`app/mqtt_to_kafka.py`)**: Jembatan dengan *manual acknowledgment* menuju Kafka setelah konfirmasi penulisan berhasil.
* **Apache Kafka KRaft (`:9092`)**: Antrean pesan berdaya tahan tinggi tanpa ZooKeeper (topik `telematics.raw`, kunci partisi `device_id`).
* **MongoDB 7.0 (`:27018`)**: Gudang arsip mentah (`raw_events` dan karantina `raw_invalid`) dengan *unique compound index* `(source.topic, source.partition, source.offset)`.
* **Apache Spark Structured Streaming 3.5.3 (`app/spark_stream.py`)**: Mesin hitung *real-time* dengan *watermark* 120 detik, *tumbling window* 1 menit & 15 menit (`max_by` untuk status gerak eksklusif), deteksi *driving signatures*, dan *state machine* penurunan BBM saat berhenti.
* **MySQL 8.0 (`:3307`)**: Basis data referensi (*Master Data*) berisi 5 tabel (`vehicles`, `drivers`, `routes`, `driver_assignments`, `thresholds`).
* **Pandas + Apache Airflow 2.10.5 (`dags/fleet_daily.py`, `:8080`)**: Penjadwal harian pukul 01.00 WIB (`Asia/Jakarta`) untuk ekstraksi per *chunk* (`5.000` dokumen), *enrichment* MySQL, pembersihan 4 aturan Data Quality, dan rekonsiliasi terhadap `/data/injection-ledger.jsonl`.
* **PostgreSQL 16 (`:5433`)**: Data Warehouse Star Schema (5 dimensi, 5 fakta, 2 *view* analitik, 3 tabel audit DQ, serta tabel *sink real-time*) dengan pemuatan idempoten `ON CONFLICT DO UPDATE`.
* **Flask Command Center (`app/dashboard.py`, `:5000`)**: Antarmuka web lokal (peta SVG vektor 4 koridor Jawa Timur tanpa API berbayar, 8 kartu KPI, filter interaktif, dan 14 REST API).

---

## 3. Perbedaan Menjalankan Kode di PowerShell, Terminal VS Code, dan Docker

* **Windows PowerShell** dan **Terminal bawaan VS Code** (`Ctrl + ~`) adalah **shell yang sama persis** di Windows. Perintah yang jalan di PowerShell pasti identik di Terminal VS Code; VS Code hanya menyematkan jendela PowerShell di bawah editor agar kode dan terminal terlihat bersamaan.
* **Container Docker (`docker compose exec ...`)** adalah 12 komputer mini Linux terisolasi yang sudah berisi Kafka, Spark, Airflow, MongoDB, MySQL, PostgreSQL, dan Flask siap pakai. Menjalankan `docker compose exec -T dashboard python ...` mengirim perintah dari PowerShell/VS Code ke dalam container sehingga hasilnya 100% seragam di laptop siapa pun (termasuk komputer dosen).

---

## 4. Peta Lengkap Struktur Repositori GitHub (`Tugas_Akhir_PID`)

```text
Tugas_Akhir_PID/
├── docker-compose.yml                  # Orkestrasi 12 layanan lokal (tanpa cloud berbayar)
├── .env.example                        # Template kredensial & parameter lokal
├── requirements.txt                    # Dependensi Python layanan inti
├── demo_individu.ps1                   # Skrip PowerShell 1-klik uji full end-to-end & buka web
├── vercel.json                         # Konfigurasi hosting live preview Dashboard di Vercel
├── README.md                           # Panduan utama menjalankan proyek dari nol
├── RINGKASAN_LENGKAP_PROYEK_PID_4B.md  # Dokumen ringkasan menyeluruh obrolan & proyek ini
├── laporan.md                          # Laporan akhir lengkap (format Markdown)
├── spec.md                             # Spesifikasi teknis kontrak sistem (/to-specs)
├── RUBRIK.md & TOPIK-4.md              # Acuan rubrik penilaian & ketentuan Topik 4B
├── slides.pdf                          # Deck presentasi final (10 halaman 16:9)
├── video-demo.link                     # Tautan rekaman video demo Unlisted (maks. 5 menit)
├── AGENT.md & AGENTS.md                # Pedoman kerja & kontrak tim
├── app/
│   ├── routes_data.py                  # Geometri OSRM 4 koridor Jawa Timur + master 20 truk & sopir
│   ├── domain.py                       # Generator event deterministik, 4 data kotor, & rumus signature
│   ├── simulator.py                    # Publisher MQTT QoS 1 live (20 truk @ 1 Hz)
│   ├── backfill.py                     # Generator historis 7 hari & pemanggil ETL otomatis
│   ├── mqtt_to_kafka.py                # Bridge MQTT -> Kafka dengan manual ACK
│   ├── kafka_to_mongo.py               # Consumer Kafka -> MongoDB raw_events & raw_invalid
│   ├── spark_stream.py                 # Spark Structured Streaming (window 1m/15m, signature, BBM)
│   └── dashboard.py                    # Flask Command Center & 14 endpoint REST API
├── dags/
│   └── fleet_daily.py                  # Airflow DAG (01:00 WIB) + ETL Pandas chunked + 4 aturan DQ
├── mysql/init/01-master.sql            # DDL & seed 5 tabel Master Data MySQL 8.0
├── postgres/init/
│   ├── 01-create-airflow.sql           # Inisialisasi database metadata Airflow
│   └── 02-warehouse.sql                # DDL Star Schema (5 dimensi, 5 fakta, 2 view, 3 tabel DQ)
├── docker/
│   ├── app.Dockerfile                  # Image Python 3.11 + app/, dags/, tests/
│   ├── spark.Dockerfile                # Image PySpark 3.5.3 + OpenJDK 17 + Kafka JAR lokal
│   └── airflow.Dockerfile              # Image Apache Airflow 2.10.5 + Pandas + driver DB
├── mosquitto/mosquitto.conf            # Konfigurasi broker MQTT Mosquitto
├── tests/test_domain.py                # 10 unit & acceptance tests (TDD)
├── public/                             # Paket statis + snapshot JSON & diagram untuk Vercel
├── scripts/
│   ├── export_vercel_snapshot.py       # Ekspor snapshot aktual dari PostgreSQL ke public/
│   ├── generate_milestone_and_final_docs.py # Pembangkit dokumen Word W1, W3, W5, W6, & Panduan
│   └── build_laporan_akademis.py       # Pembangkit Laporan_PID_4B.docx (TNR + Courier, 0 garis)
├── tickets/                            # 12 tiket kerja (T01–T12, 30 poin/anggota) & README
├── refleksi/                           # Refleksi individu 3 anggota tim
├── docs/                               # 4 gambar PNG, catatan grill/code-review/retro, & panduan
└── deliverables/                       # Paket lengkap dokumen MS Word (.docx) & README
```

---

## 5. Kepatuhan 6 Tahapan Workflow Dosen & Pembagian Peran Tim (3 Anggota)

### A. Artefak 6 Tahap Workflow Wajib
1. **`1. Grill with docs`** $\rightarrow$ `docs/grill-with-docs.md` & `AGENT.md`
2. **`2. To spec`** $\rightarrow$ `spec.md`
3. **`3. To tickets`** $\rightarrow$ `tickets/README.md` & `tickets/T01`–`T12` (berimbang **30 poin per anggota**)
4. **`4. Implement` (TDD)** $\rightarrow$ `tests/test_domain.py` (**10/10 OK**) + kode `app/`, `dags/`, `mysql/`, `postgres/`
5. **`5. Code review`** $\rightarrow$ `docs/code-review.md`
6. **`6. Retro`** $\rightarrow$ `docs/retro.md` & `refleksi/*.md`

### B. Pembagian Tugas 3 Anggota Tim & 9 Tiket Finalisasi (`F01–F09`)
* **Anggota A — Bimo Satrio (`245150300111060` — konfirmasi akademik · `@bimskuy1205`) | Tiket `F01, F02, F03` (30 Poin · 33,33%):**
  Integrasi Docker Compose (14 layanan: 12 persisten + 2 *one-shot*), bukti run asli Terminal VS Code, finalisasi laporan akhir (`laporan.md` & Google Docs), serta rekaman video demo ($\le 5$ menit).
* **Anggota B — Shelly Pasaribu (`245150300111044` · `@shellyayanoya`) | Tiket `F04, F05, F06` (30 Poin · 33,33%):**
  Validasi Master Data MySQL & Star Schema PostgreSQL, validasi Spark *window* 1m/15m & kasus batas *signature*, finalisasi PPT presentasi (`slides.pdf`), serta refleksi individu dari akun sendiri.
* **Anggota C — Vico Andhika Pratama (`[Lengkapi NIM]` · `@vychoophy`) | Tiket `F07, F08, F09` (30 Poin · 33,33%):**
  Uji independen ETL Pandas & rekonsiliasi 4 aturan Data Quality, validasi Airflow DAG `fleet_daily` & idempotensi historis, *smoke test* Dashboard lokal (13 endpoint API + halaman utama), serta refleksi individu dari akun sendiri.

---

## 6. Panduan Lengkap Demo & Pengujian Step-by-Step (0 Error — PowerShell / Terminal VS Code)

### Cara Cepat 1-Klik (Menjalankan Semua Verifikasi & Membuka 3 Tab Web Otomatis)
```powershell
cd "C:\Users\ASUS\Documents\PID\Proyek_Akhir_PID_4B"
.\demo_individu.ps1
```

### Cara Step-by-Step (Siap Copy-Paste Saat Presentasi atau Evaluasi Dosen)

#### Tahap 0 — Clone (Bila di Komputer Baru) & Nyalakan 12 Layanan Docker
```powershell
git clone https://github.com/bimskuy1205/Tugas_Akhir_PID.git
cd Tugas_Akhir_PID
Copy-Item .env.example .env -Force
docker compose up --build -d
docker compose ps
```

#### Tahap 1 — Tunjukkan Artefak 6 Workflow & Jalankan 10 Unit Test TDD di Kontainer
```powershell
Get-ChildItem -Path AGENT.md, spec.md, slides.pdf, video-demo.link, docs\*, tickets\*, refleksi\* | Select-Object Name, Length | Format-Table -AutoSize
docker compose exec -T dashboard python -m unittest discover -s tests -v
```

#### Tahap 2 — Verifikasi Simulator 1 Hz $\rightarrow$ MQTT $\rightarrow$ Kafka $\rightarrow$ MongoDB Raw
```powershell
docker compose logs --tail=6 simulator mqtt-bridge raw-writer
docker compose exec -T mongo mongosh -u fleet_app -p change-me-mongo-locally --authenticationDatabase admin fleet --quiet --eval "printjson({raw_events_count: db.raw_events.countDocuments(), raw_invalid_count: db.raw_invalid.countDocuments(), sample_event: db.raw_events.findOne({}, {_id:0, 'payload.event_id':1, 'payload.vehicle_id':1, 'payload.driver_id':1, 'payload.route_id':1, 'payload.timestamp':1, 'payload.data.speed_kmh':1, 'payload.data.accel_ms2':1, 'payload.data.fuel_l':1, 'payload.data.engine_temp_c':1})})"
```

#### Tahap 3 — Verifikasi Spark Structured Streaming (Window 1m/15m, Signatures, & Alert BBM)
```powershell
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT window_minutes, COUNT(*) AS total_rows, ROUND(AVG(avg_speed_kmh)::numeric, 2) AS mean_speed_kmh, COUNT(*) FILTER (WHERE COALESCE(last_speed_kmh, avg_speed_kmh) > 1.0) AS moving_rows, COUNT(*) FILTER (WHERE COALESCE(last_speed_kmh, avg_speed_kmh) <= 1.0) AS stopped_rows FROM realtime_windows GROUP BY window_minutes ORDER BY window_minutes;"
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT signature_type, COUNT(*) AS total_events, ROUND(MIN(measured_value)::numeric, 2) AS min_val, ROUND(MAX(measured_value)::numeric, 2) AS max_val FROM realtime_signatures GROUP BY signature_type ORDER BY total_events DESC;"
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT vehicle_id, detected_at, ROUND(start_fuel_l::numeric, 2) AS start_l, ROUND(end_fuel_l::numeric, 2) AS end_l, ROUND(drop_pct::numeric, 2) AS drop_pct, rule FROM realtime_fuel_alerts ORDER BY detected_at DESC LIMIT 5;"
```

#### Tahap 4 — Verifikasi MySQL Master, Airflow DAG `fleet_daily`, & Rekonsiliasi Data Quality 100%
```powershell
docker compose exec -T mysql mysql -ufleet_app -pchange-me-locally fleet -e "SELECT (SELECT COUNT(*) FROM vehicles) AS vehicles, (SELECT COUNT(*) FROM drivers) AS drivers, (SELECT COUNT(*) FROM routes) AS routes, (SELECT COUNT(*) FROM driver_assignments) AS assignments, (SELECT COUNT(*) FROM thresholds) AS thresholds;"
docker compose exec -T airflow-webserver airflow dags list-runs -d fleet_daily
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "WITH latest_runs AS (SELECT DISTINCT ON (interval_start) run_id FROM dq_runs ORDER BY interval_start, completed_at DESC) SELECT m.rule_name, SUM(m.injected_count) AS injected, SUM(m.detected_count) AS detected, SUM(m.true_positive_count) AS tp, SUM(m.false_positive_count) AS fp, SUM(m.false_negative_count) AS fn, ROUND((100.0 * SUM(m.true_positive_count) / NULLIF(SUM(m.detected_count), 0))::numeric, 2) AS precision_pct, ROUND((100.0 * SUM(m.true_positive_count) / NULLIF(SUM(m.injected_count), 0))::numeric, 2) AS recall_pct FROM dq_rule_metrics m JOIN latest_runs lr USING (run_id) GROUP BY m.rule_name ORDER BY m.rule_name;"
```

#### Tahap 5 — Verifikasi Star Schema 7 Hari & 3 Temuan Analitik
```powershell
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT 'dim_vehicle' AS table_name, COUNT(*) AS rows FROM dim_vehicle UNION ALL SELECT 'dim_driver', COUNT(*) FROM dim_driver UNION ALL SELECT 'dim_route', COUNT(*) FROM dim_route UNION ALL SELECT 'dim_date', COUNT(*) FROM dim_date UNION ALL SELECT 'dim_location', COUNT(*) FROM dim_location UNION ALL SELECT 'fact_telematics', COUNT(*) FROM fact_telematics UNION ALL SELECT 'fact_trip', COUNT(*) FROM fact_trip UNION ALL SELECT 'fact_driving_events', COUNT(*) FROM fact_driving_events UNION ALL SELECT 'fact_fuel_alerts', COUNT(*) FROM fact_fuel_alerts UNION ALL SELECT 'fact_driver_daily', COUNT(*) FROM fact_driver_daily;"
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "(SELECT 'TERBAIK' AS kategori, d.driver_id, d.display_name, v.vehicle_id, ROUND(SUM(f.distance_km)::numeric, 2) AS total_km, SUM(f.harsh_braking_count) AS brake, SUM(f.harsh_acceleration_count) AS accel, SUM(f.overspeed_count) AS over_spd, ROUND(AVG(f.score)::numeric, 2) AS avg_score FROM fact_driver_daily f JOIN dim_driver d USING (driver_key) JOIN dim_vehicle v USING (vehicle_key) GROUP BY d.driver_id, d.display_name, v.vehicle_id ORDER BY avg_score DESC, total_km DESC LIMIT 3) UNION ALL (SELECT 'TERBURUK' AS kategori, d.driver_id, d.display_name, v.vehicle_id, ROUND(SUM(f.distance_km)::numeric, 2) AS total_km, SUM(f.harsh_braking_count) AS brake, SUM(f.harsh_acceleration_count) AS accel, SUM(f.overspeed_count) AS over_spd, ROUND(AVG(f.score)::numeric, 2) AS avg_score FROM fact_driver_daily f JOIN dim_driver d USING (driver_key) JOIN dim_vehicle v USING (vehicle_key) GROUP BY d.driver_id, d.display_name, v.vehicle_id ORDER BY avg_score ASC, total_km ASC LIMIT 3);"
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT v.vehicle_id, r.route_id, ROUND(SUM(t.distance_km)::numeric, 2) AS distance_km, ROUND(SUM(t.valid_fuel_used_l)::numeric, 2) AS moving_fuel_l, ROUND((SUM(t.distance_km)/NULLIF(SUM(t.valid_fuel_used_l),0))::numeric, 2) AS km_per_liter, COALESCE(a.alert_episodes, 0) AS stationary_fuel_alerts FROM fact_trip t JOIN dim_vehicle v USING (vehicle_key) JOIN dim_route r USING (route_key) LEFT JOIN (SELECT vehicle_key, COUNT(*) AS alert_episodes FROM fact_fuel_alerts GROUP BY vehicle_key) a USING (vehicle_key) GROUP BY v.vehicle_id, r.route_id, a.alert_episodes ORDER BY stationary_fuel_alerts DESC, km_per_liter ASC LIMIT 6;"
```

#### Tahap 6 — Cek API Web, Buka Browser, Cheat-Sheet Tanya Jawab, & Stop
```powershell
Invoke-RestMethod -Uri "http://localhost:5000/api/health" | ConvertTo-Json -Depth 4
Invoke-RestMethod -Uri "http://localhost:5000/api/summary" | ConvertTo-Json -Depth 4
Start-Process "http://localhost:5000"
Start-Process "http://localhost:8080"   # Login Airflow: admin / change-me-airflow-locally

# Cheat-sheet ubah threshold overspeed di MySQL Master (saat tanya jawab dosen):
docker compose exec -T mysql mysql -ufleet_app -pchange-me-locally fleet -e "UPDATE thresholds SET threshold_value = 85.0 WHERE rule_name = 'overspeed_kmh'; SELECT * FROM thresholds;"
docker compose exec -T mysql mysql -ufleet_app -pchange-me-locally fleet -e "UPDATE thresholds SET threshold_value = 90.0 WHERE rule_name = 'overspeed_kmh';"

# Matikan container sementara tanpa menghapus data 7 hari:
docker compose stop
```

---

## 7. Ringkasan Hasil Pengujian Aktual & 3 Temuan Analitik 7 Hari

| Metrik / Komponen | Hasil Terverifikasi |
| :--- | :--- |
| **12 Kontainer Docker & Konsumsi RAM** | 12/12 `Up` / `(healthy)`, total RAM `< 2,1 GiB`, 0 *traceback* di seluruh log |
| **Unit Test TDD & HTTP Endpoints** | **10/10 unit test lulus (`OK`)**, **15/15 endpoint Flask & Airflow `HTTP 200 OK`**, 0 *console error* di browser |
| **Backfill 7 Hari & Data Mentah MongoDB** | `148.128` dokumen backfill (`146.720` dasar + `1.408` duplikat), terus bertambah live (`234.802+` dokumen), `raw_invalid = 0` |
| **Rekonsiliasi Data Quality (4 Aturan)** | `missing: 1.395`, `duplicate: 1.408`, `gps_jump: 1.438`, `out_of_order: 2.814` — **Precision 100,00% & Recall 100,00% (`FP = 0, FN = 0`)** |
| **Populasi Star Schema 7 Hari** | `fact_telematics: 142.499`, `fact_trip: 140`, `fact_driving_events: 3.064`, `fact_fuel_alerts: 21`, `fact_driver_daily: 140`, `dim_location: 31.655` |
| **Temuan 1 — Peringkat Pengemudi 7 Hari** | **Terbaik:** `DRV-007` (Rizky Pratama, Skor **100,00**, `4,49 km/L`), `DRV-011` (`100,00`), `DRV-003` (`100,00`). **Terburuk:** `DRV-020` (Darmawan Putra, Skor **53,12**, `2,43 km/L`), `DRV-001` (`56,36`). |
| **Temuan 2 — Efisiensi BBM & Isolasi Alert** | Rata-rata armada **`3,40 km/L`** (`4,53 km/L` pengemudi teladan vs `2,76 km/L` agresif — 39% lebih boros). **21 episode** penurunan BBM `> 10%` saat berhenti pada `TRK-001`, `TRK-006`, `TRK-014` (`-12,04%` s/d `-12,06%`) terisolasi di `fact_fuel_alerts`. |
| **Temuan 3 — Dampak Karantina `gps_jump`** | Karantina 100% atas `1.438` `gps_jump` mencegah pembengkakan jarak semu `63.962,24 km` (**`+101,2%`**) yang jika lolos akan memalsukan skor `DRV-020` dari `53,12` menjadi seolah-olah `76,56`. |

---

## 8. Daftar Lengkap Dokumen MS Word (`.docx`) di `deliverables/`

1. `deliverables/Laporan_PID_4B.docx` *(Format akademis UB: Sampul + Logo UB utuh, Times New Roman, Courier New khusus 17 blok kode & perintah uji dosen, 0 garis bawah judul, 4 gambar teknis, 12 bab lengkap — juga tersedia di Google Docs)*
2. `deliverables/Milestone_W1_Proposal_PID_4B.docx` *(Milestone Minggu 1 — 7 poin pass/fail)*
3. `deliverables/Milestone_W3_Checkpoint1_PID_4B.docx` *(Milestone Minggu 3 — 8 poin pass/fail)*
4. `deliverables/Milestone_W5_Checkpoint2_PID_4B.docx` *(Milestone Minggu 5 — 10 poin pass/fail)*
5. `deliverables/Milestone_W6_Final_PID_4B.docx` *(Milestone Minggu 6 — Final, Demo, Slide/Video, Refleksi, & Matriks Rubrik 100%)*
6. `deliverables/Panduan_PID_4B.docx`, `deliverables/Panduan_Operasional_PID_4B.docx`, `deliverables/Panduan_Eksekusi_3_Kondisi_PID_4B.docx`, `deliverables/Template_Progres_Dosen_PID_4B.docx`, dan `deliverables/README.md`.
