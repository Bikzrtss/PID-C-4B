# Proyek Akhir Pengolahan dan Integrasi Data (PID)
## Topik 4 Varian B — Fleet Telematics (Armada Truk Logistik)

Sistem pengolahan dan integrasi data *end-to-end* untuk memantau **20 truk logistik antarkota di empat koridor jalan Jawa Timur** secara *real-time* sekaligus menganalisis kinerja operasional historis selama 7 hari. Proyek ini memadukan seluruh sepuluh materi mata kuliah Pengolahan dan Integrasi Data (MySQL, MongoDB, ETL-Pandas, Data Quality, Data Warehouse, Apache Airflow, Batch & Stream Processing, Apache Kafka, IoT-Kafka/MQTT, dan Apache Spark) dalam satu arsitektur lokal berbasis **Docker Compose**.

* **Mata Kuliah:** Pengolahan dan Integrasi Data (PID) — Kelas C
* **Topik & Varian:** Topik 4 Varian B (*Fleet Telematics — Truk Logistik*)
* **Repositori GitHub:** https://github.com/bimskuy1205/Tugas_Akhir_PID
* **Preview Live Dashboard (Vercel Edge):** https://tugas-akhir-pid.vercel.app *(tampilan publik berbasis snapshot terverifikasi dari warehouse 7 hari + animasi GPS 20 truk; sistem utama tetap berjalan 100% lokal di Docker Compose)*

---

## 1. Gambaran Sederhana: Tugas Ini Sebenarnya Membuat Apa?

Bayangkan sebuah perusahaan ekspedisi di Surabaya yang mengoperasikan **20 truk logistik** menuju Malang, Probolinggo, Jombang, dan Tuban. Manajemen ingin mengetahui dua hal sekaligus:

1. **Kondisi saat ini (*Real-Time / Jalur Cepat*):** Di mana posisi setiap truk sekarang, berapa kecepatannya, sopir mana yang baru saja mengerem mendadak (*harsh braking*), mengebut (*overspeed*), atau truk mana yang bahan bakarnya mendadak berkurang lebih dari 10% saat sedang parkir (dugaan kebocoran atau pencurian BBM).
2. **Evaluasi mingguan (*Historis 7 Hari / Jalur Batch*):** Selama satu minggu terakhir, siapa pengemudi paling disiplin dan paling berisiko, berapa efisiensi bahan bakar (km/L) setiap truk, serta seberapa banyak data sensor yang rusak (hilang, ganda, loncatan GPS, atau datang terlambat) yang harus dibersihkan terlebih dahulu sebelum masuk laporan manajemen.

Karena proyek ini tidak memakai perangkat GPS fisik, seluruh data sensor dibangkitkan oleh **simulator Python** buatan kelompok sendiri, lalu dialirkan melalui seluruh rangkaian teknologi yang dipelajari selama 10 minggu kuliah:

```text
Simulator Python (20 Truk · 1 Hz)
   └──MQTT──▶ Mosquitto ──▶ Bridge ──▶ Kafka ──▶ Spark Structured Streaming ──▶ Agregat 1m/15m & Alert
                                          │                                            │
                                          ▼                                            ▼
                                    MongoDB (Raw)                               Dashboard Flask
                                          │                                   (http://localhost:5000)
                                          ▼                                            ▲
  MySQL (Data Master) ──▶ Airflow DAG (ETL Pandas + Data Quality) ──▶ PostgreSQL (Star Schema 7 Hari)
```

![Diagram Arsitektur Pipeline End-to-End Topik 4B](docs/arsitektur.png)

---

## 2. Pembagian Peran Tim & 9 Tiket Finalisasi (`F01–F09` · 30 Poin / Anggota)

Setiap anggota memegang komponen teknis serta tiket finalisasi yang jelas (`tickets/FINALIZATION_F01_F09.md`, dapat dipublikasikan ke GitHub Issues lewat `bash buat_tiket_pid_4b.sh`) agar riwayat *commit*/PR asli dan refleksi pribadi masing-masing anggota memenuhi rubrik kontribusi individu.

| Anggota | Identitas & Akun GitHub | Peran Utama & Fokus Finalisasi (33,33% / Anggota) | Berkas Kode yang Dikuasai | Tiket Finalisasi |
| :--- | :--- | :--- | :--- | :--- |
| **Anggota A** | **Bimo Satrio** (`245150300111060` — konfirmasi akademik) · `@bimskuy1205` | Integrasi Docker Compose (14 layanan: 12 persisten + 2 *one-shot*), Simulator 20 Truk, Laporan Akhir, & Video Demo ($\le 5$ menit) | `docker-compose.yml`, `app/routes_data.py`, `app/domain.py`, `app/simulator.py`, `app/mqtt_to_kafka.py`, `app/kafka_to_mongo.py`, `laporan.md`, `video-demo.link` | `F01, F02, F03` (30 poin) |
| **Anggota B** | **Shelly Pasaribu** (`245150300111044`) · `@shellyayanoya` | Validasi Master Data MySQL & Star Schema PostgreSQL, Validasi Spark Window (1m/15m) & Kasus Batas Signature, serta Finalisasi PPT Presentasi (`slides.pdf`) | `mysql/init/01-master.sql`, `postgres/init/02-warehouse.sql`, `app/spark_stream.py`, `app/backfill.py`, `slides.pdf` | `F04, F05, F06` (30 poin) |
| **Anggota C** | **Vico Andhika Pratama** (`[Lengkapi NIM]`) · `@vychoophy` | Uji Independen ETL Pandas & 4 Aturan Data Quality, Validasi Airflow DAG `fleet_daily`, serta *Smoke Test* Dashboard Lokal & 13 Endpoint API | `dags/fleet_daily.py`, `app/dashboard.py`, `tests/test_domain.py`, `tests/test_etl_and_api.py` | `F07, F08, F09` (30 poin) |

> **Catatan Fakta Sistem:** `docker-compose.yml` mendefinisikan **14 layanan** (**12 layanan persisten** + **2 job inisialisasi *one-shot*** `backfill` & `airflow-init` yang berakhir `Exited (0)`). Dashboard Flask menyediakan **13 endpoint API/health** + **1 halaman utama HTML (`/`)**. Preview Vercel (`https://tugas-akhir-pid.vercel.app`) menampilkan *snapshot* statis `17–23 November 2026` terpisah dari demo utama lokal Docker Compose (`http://localhost:5000`). Lihat audit lengkap pada [`AUDIT_FINAL_PID_4B.md`](AUDIT_FINAL_PID_4B.md).

---

## 3. Memahami Perbedaan PowerShell, Terminal VS Code, dan Docker

Bagi anggota tim yang baru pertama kali menjalankan proyek berbasis container, berikut perbedaan ketiga lingkungan tersebut agar tidak bingung saat demo:

| Lingkungan | Penjelasan Sederhana | Kapan Digunakan? |
| :--- | :--- | :--- |
| **Windows PowerShell** | Aplikasi baris perintah (*command line*) bawaan Windows untuk mengetik perintah sistem (`cd`, `git`, `docker compose`). | Saat menjalankan proyek langsung tanpa membuka editor kode, atau saat menjalankan skrip 1-klik `.\demo_individu.ps1`. |
| **Terminal di VS Code** | **Bukan sistem yang berbeda** — di Windows, Terminal bawaan VS Code sejatinya adalah jendela PowerShell yang disematkan langsung di bawah editor kode agar Anda bisa melihat kode sekaligus mengetik perintah dalam satu layar. | Saat sedang mengedit kode program, mengecek berkas, atau mendemokan cuplikan kode dan hasil terminal secara berdampingan. |
| **Container Docker (`docker compose exec ...`)** | Komputer mini terisolasi berbasis Linux yang berjalan di dalam laptop Anda. Semua aplikasi berat (Kafka, Spark, Airflow, MongoDB, MySQL, PostgreSQL, Flask) sudah terpasang rapi beserta versinya di dalam container sehingga tidak perlu menginstal manual di Windows. | Saat Anda mengetik `docker compose exec -T postgres psql ...` atau `docker compose exec -T dashboard python ...`, perintah tersebut dikirim dari PowerShell/VS Code **masuk ke dalam** container Linux agar hasilnya selalu seragam di laptop siapa pun (termasuk komputer dosen). |

---

## 4. Peta Lengkap Isi Repositori GitHub (`Tugas_Akhir_PID`)

Agar struktur proyek mudah dipahami seluruh anggota tim maupun dosen penguji, berikut fungsi setiap folder dan berkas utama di dalam repositori:

```text
Tugas_Akhir_PID/
├── docker-compose.yml            # Cetak biru utama yang menyalakan seluruh 14 layanan (12 persisten + 2 one-shot)
├── .env.example                  # Contoh konfigurasi kredensial lokal (disalin menjadi .env sebelum run)
├── requirements.txt              # Daftar pustaka Python untuk layanan inti (Flask, Pandas, Kafka, MQTT, dll.)
├── scripts/run_demo_vscode.sh    # Skrip verifikasi 6 tahap 1-klik untuk Terminal VS Code (Bash/WSL/DevContainer)
├── demo_individu.cmd             # Skrip 1-klik Windows PowerShell 5.1 & CMD (bebas blokir ExecutionPolicy!)
├── demo_individu.ps1             # Skrip PowerShell alternatif jika ExecutionPolicy RemoteSigned aktif
├── vercel.json                   # Konfigurasi hosting preview publik Dashboard di Vercel
├── README.md                     # Panduan utama (berkas yang sedang Anda baca)
├── laporan.md                    # Laporan akhir lengkap 15 bab (sumber utama laporan proyek)
├── NASKAH_VIDEO_DEMO_5MENIT_PID_4B.md  # Naskah lengkap detik-per-detik video demo 5 menit di VS Code
├── ISIAN_LENGKAP_PPT_CANVA_PID_4B.md   # Teks lengkap 11 slide PPT siap copas & tersinkron ke Canva
├── spec.md                       # Spesifikasi kontrak teknis proyek (hasil tahap /to-specs)
├── RUBRIK.md & TOPIK-4.md        # Dokumen acuan rubrik penilaian & ketentuan Topik 4 dari dosen
├── slides.pdf                    # Materi presentasi final (Canva editable: https://canva.link/wk9frjholfaf3w2)
├── video-demo.link               # Tautan rekaman video demo Unlisted (maksimal 5 menit)
├── AGENT.md & AGENTS.md          # Aturan kerja & catatan alur rekayasa proyek
│
├── app/                          # Kode inti Python untuk jalur streaming, simulator, dan dashboard
│   ├── routes_data.py            # Data 4 koridor jalan nyata Jawa Timur (OSRM) + daftar 20 truk & 20 sopir
│   ├── domain.py                 # Rumus domain: pembuat event GPS, 4 data kotor, harsh/overspeed, skor, & BBM
│   ├── simulator.py              # Mengirim data 20 truk setiap 1 detik (1 Hz) ke MQTT Broker
│   ├── backfill.py               # Membentuk data historis 7 hari (148.128 raw event) & mengisi warehouse otomatis
│   ├── mqtt_to_kafka.py          # Jembatan (bridge) yang meneruskan pesan MQTT ke Kafka dengan manual ACK
│   ├── kafka_to_mongo.py         # Pengarsip pesan mentah dari Kafka ke MongoDB (raw_events & raw_invalid)
│   ├── spark_stream.py           # Spark Structured Streaming: window 1m/15m, watermark 120s, & alert real-time
│   └── dashboard.py              # Server Web Flask & 13 API/health endpoints + '/' HTML (peta SVG lokal, KPI live, & analitik 7 hari)
│
├── dags/
│   └── fleet_daily.py            # Airflow DAG terjadwal (01:00 WIB) + ETL Pandas per-chunk + 4 aturan Data Quality
│
├── mysql/init/
│   └── 01-master.sql             # Pembuatan & pengisian awal 5 tabel Master Data di MySQL 8.0
│
├── postgres/init/
│   ├── 01-create-airflow.sql     # Membuat database terpisah khusus metadata Apache Airflow
│   └── 02-warehouse.sql          # Skema Star Schema (5 dimensi, 5 fakta, 2 view analitik, 3 tabel audit DQ)
│
├── docker/                       # Resep pembuatan image Docker masing-masing layanan
│   ├── app.Dockerfile            # Image Python 3.11 untuk simulator, bridge, raw-writer, backfill, & dashboard
│   ├── spark.Dockerfile          # Image PySpark 3.5.3 + OpenJDK 17 + konektor Kafka JAR lokal
│   └── airflow.Dockerfile        # Image Apache Airflow 2.10.5 + Pandas + driver MySQL/Mongo/Postgres
│
├── mosquitto/
│   └── mosquitto.conf            # Konfigurasi broker MQTT Mosquitto (port 1883, persistensi data)
│
├── tests/
│   ├── test_domain.py            # 10 unit & acceptance tests (TDD) rumus domain & batas aturan
│   └── test_etl_and_api.py       # 12 test kontrak ETL, Data Quality, Docker 14 layanan, 13 API, & snapshot JSON (total 22/22 OK)
│
├── public/                       # Paket tampilan statis + snapshot JSON terverifikasi untuk preview Vercel
├── scripts/
│   ├── export_vercel_snapshot.py # Mengekspor data aktual dari PostgreSQL lokal ke public/ untuk Vercel
│   └── generate_milestone_and_final_docs.py # Pembangkit otomatis dokumen Word (.docx) W1, W3, W5, W6, & Laporan
│
├── tickets/                      # Rincian 12 tiket pembagian kerja (T01–T12, masing-masing 30 poin/anggota)
├── refleksi/                     # Berkas refleksi individu tiap anggota (NIM_Nama.md)
├── docs/                         # Diagram PNG, screenshot live, catatan grill/code-review/retro, & panduan Markdown
└── deliverables/                 # Paket lengkap dokumen Microsoft Word (.docx) siap baca & kumpul
```

---

## 5. Cara Menjalankan Sistem dari Nol (PowerShell / Terminal VS Code)

### Prasyarat
1. **Docker Desktop** sudah terpasang dan dalam keadaan berjalan (*Engine running*).
2. Alokasi memori Docker minimal **2,5 GB RAM** (disarankan 4 GB) dan ruang penyimpanan kosong minimal 4 GB.
3. Port lokal yang dipakai bebas dari konflik: `5000` (Dashboard), `8080` (Airflow), `1883` (MQTT), `9092` (Kafka), `27018` (MongoDB), `3307` (MySQL), `5433` (PostgreSQL).

### Langkah 1 — Clone dan Menyalakan 14 Layanan Docker di Terminal VS Code (Git Bash / WSL)

Buka folder repositori di **VS Code**, pilih **Terminal $\rightarrow$ New Terminal $\rightarrow$ Git Bash** (atau WSL), lalu jalankan:

```bash
git clone https://github.com/bimskuy1205/Tugas_Akhir_PID.git
cd Tugas_Akhir_PID
test -f .env || cp .env.example .env
docker compose config --quiet
docker compose up --build -d
docker compose ps -a
```

*(Pastikan 12 layanan persisten berstatus `Up` / `healthy`, sedangkan 2 job inisialisasi `backfill` dan `airflow-init` berakhir dengan status `Exited (0)`).*

### Langkah 2 — Menjalankan 22 Pengujian Otomatis & Skrip Demo Terminal VS Code

```bash
# Opsi A: Jalankan skrip verifikasi lengkap Terminal VS Code (menyimpan log bukti ke docs/evidence/)
bash scripts/run_demo_vscode.sh

# Opsi B: Jalankan 22 pengujian otomatis (10 unit test domain + 12 test ETL/DQ/API/kontrak)
docker compose exec -T dashboard python -m unittest discover -s tests -v

# Opsi C: Publikasikan 9 GitHub Issues finalisasi (F01-F09) untuk @bimskuy1205, @shellyayanoya, & @vychoophy
gh auth login
bash buat_tiket_pid_4b.sh
```

### Langkah 3 — Membuka Antarmuka Web

* **Dashboard Fleet Command Center (Lokal Docker):** http://localhost:5000
* **API Healthcheck & Ringkasan JSON:** http://localhost:5000/api/health dan http://localhost:5000/api/summary
* **Apache Airflow Webserver:** http://localhost:8080 *(Username: `admin`, Password sesuai `.env`: `change-me-airflow-locally`)*
* **Preview Cloud (Vercel):** https://tugas-akhir-pid.vercel.app

### Langkah 4 — Perintah Uji Per Peran (Untuk Presentasi Kelompok 3 Orang)

* **Anggota A (Bimo — Infrastruktur, Simulator, MQTT, Kafka, MongoDB):**
  ```bash
  docker compose ps -a
  docker compose logs --tail=6 simulator mqtt-bridge raw-writer
  docker compose exec -T mongo mongosh "mongodb://fleet_app:change-me-mongo-locally@127.0.0.1:27017/fleet?authSource=admin&serverSelectionTimeoutMS=30000" --quiet --eval "printjson({raw_events: db.raw_events.estimatedDocumentCount(), raw_invalid: db.raw_invalid.estimatedDocumentCount()})"
  ```
* **Anggota B (Shelly — MySQL Master, Spark Streaming, Star Schema, Analisis 7 Hari):**
  ```bash
  docker compose exec -T -e MYSQL_PWD=change-me-locally mysql mysql -ufleet_app fleet -e "SELECT * FROM thresholds;"
  docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT window_minutes, COUNT(*) AS rows, ROUND(AVG(avg_speed_kmh)::numeric,2) AS avg_kmh FROM realtime_windows GROUP BY window_minutes ORDER BY window_minutes;"
  docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT signature_type, COUNT(*) AS total FROM realtime_signatures GROUP BY signature_type ORDER BY total DESC;"
  ```
* **Anggota C (Vico — Airflow DAG, Data Quality 4 Aturan, Dashboard, 22 Pengujian Otomatis):**
  ```bash
  docker compose exec -T dashboard python -m unittest discover -s tests -v
  curl -fsS http://localhost:8080/health
  docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "WITH latest_runs AS (SELECT DISTINCT ON (interval_start) run_id FROM dq_runs ORDER BY interval_start, completed_at DESC) SELECT m.rule_name, SUM(m.injected_count) AS injected, SUM(m.detected_count) AS detected, SUM(m.true_positive_count) AS tp, SUM(m.false_positive_count) AS fp, SUM(m.false_negative_count) AS fn FROM dq_rule_metrics m JOIN latest_runs lr USING (run_id) GROUP BY m.rule_name ORDER BY m.rule_name;"
  ```

### Langkah 5 — Menghentikan atau Mereset Sistem

```powershell
# Menghentikan sementara tanpa menghapus data 7 hari (disarankan seusai demo)
docker compose stop

# Menyalakan kembali dengan cepat (< 15 detik)
docker compose start

# Reset bersih seluruh database & volume untuk uji ulang dari nol
docker compose down -v
```

---

## 6. Pemetaan Kepatuhan 100% terhadap Rubrik Penilaian (`RUBRIK.md`)

| Komponen Rubrik | Bobot | Pemenuhan & Bukti pada Repositori Ini |
| :--- | :---: | :--- |
| **1. Progres (W1, W3, W5)** | **25** | Tersedia dokumen lengkap per milestone (Word `.docx` di `deliverables/` & Google Docs): `Milestone_W1_Proposal`, `Milestone_W3_Checkpoint1`, `Milestone_W5_Checkpoint2`, dan `Milestone_W6_Final`. |
| **2. Sistem Final — Core Stack & Skala** | **25** | 14 layanan (12 persisten + 2 *one-shot*) berjalan via `docker compose up`, 20 truk @ 1 Hz, backfill 7 hari (`148.128` raw $\rightarrow$ `142.499` valid), dan 4 aturan Data Quality terdeteksi dengan **Precision 100% & Recall 100%**. |
| **2. Sistem Final — Tantangan Signature** | **10** | Deteksi *harsh braking* (`< -3.5`), *harsh acceleration* (`> 3.0`), *overspeed* (`> 90.0`), skor harian & 7 hari (`DRV-007` 100,00 s/d `DRV-020` 53,12), serta 21 episode alert penurunan BBM `> 10%` saat berhenti `<= 5 menit`. |
| **2. Sistem Final — Reprodusibilitas** | **5** | Tidak bergantung API peta berbayar atau cloud; MySQL TCP healthcheck, startup bertahap hemat RAM (2,8 GiB), backfill `insert_many`, serta skrip verifikasi 6 tahap `bash scripts/run_demo_vscode.sh` (0 error). |
| **3. Laporan + Presentasi & Video Demo** | **20** | `laporan.md` + Google Docs/Word `Laporan_PID_4B` (12 bab + cuplikan kode + 5 gambar + 3 temuan + pernyataan AI), Presentasi Canva 11 slide (`https://canva.link/wk9frjholfaf3w2`), `NASKAH_VIDEO_DEMO_5MENIT_PID_4B.md`, & `video-demo.link`. |
| **4. Kontribusi Individu** | **15** | 9 GitHub Issues aktif (`#1`–`#9`, `F01–F09`, 30 poin/anggota untuk `@bimskuy1205`, `@shellyayanoya`, `@vychoophy`), berkas refleksi individu di `refleksi/`, serta cheat-sheet tanya jawab dosen. |
| **Bonus Opsional** | **+5** | **22/22 pengujian otomatis lulus** (`tests/test_domain.py` + `tests/test_etl_and_api.py`, 0 skip), 13 endpoint API + `/` HTML terverifikasi, serta *live showcase* publik di Vercel (`https://tugas-akhir-pid.vercel.app`). |
