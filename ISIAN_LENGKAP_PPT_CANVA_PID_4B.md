# Isian Lengkap PPT Presentasi — Proyek Akhir PID Topik 4B (Siap Copy-Paste & Tersinkron ke Canva)
- **Tautan Canva Editable:** https://canva.link/wk9frjholfaf3w2 (`https://www.canva.com/d/dYvb7agLxhhcGni`, Design ID: `DAHcshqXlwE`)
- **Total Slide:** 11 Slide (1920×1080, tema *Beige-Orange-Brown Illustrated Logistics*)
- **Basis Data Terverifikasi:** Eksekusi lokal Docker Compose VS Code (`run_20261204T192423Z_0aba403.log`, commit `30730e4`)

---

## SLIDE 1 — Sampul / Judul Presentasi
- **Tagline / Label Atas:** `PROYEK AKHIR PENGOLAHAN & INTEGRASI DATA (PID-C)`
- **Judul Utama:** `FLEET TELEMATICS TRUK LOGISTIK`
- **Subjudul / Identitas Tim:**
  ```text
  Topik 4 Varian B · Pipeline Siber-Fisik End-to-End (14 Layanan Docker)
  Bimo Satrio (245150300111060) · Shelly Pasaribu (245150300111044)
  Vico Andhika Pratama · FILKOM Universitas Brawijaya
  ```
- **Visual:** Ilustrasi truk logistik & paket bawaan template Canva.
- **Catatan Pembicara (Speaker Notes):** Perkenalkan topik 4 Varian B (Fleet Telematics armada truk logistik antarkota), anggota kelompok 3 orang, kelas PID-C, serta tujuan utama memadukan seluruh 10 materi kuliah PID dalam satu pipeline lokal Docker Compose.

---

## SLIDE 2 — Latar Belakang & Skala Sistem
- **Judul:** `LATAR BELAKANG & SKALA SISTEM`
- **Isi Utama:**
  ```text
  Perusahaan logistik antarkota di Jawa Timur membutuhkan pemantauan real-time sekaligus evaluasi analitik mingguan untuk 20 truk ekspedisi tanpa bergantung pada layanan cloud berbayar.

  • Skala Operasional: 20 truk (TRK-001..020) & 20 pengemudi (DRV-001..020) pada laju 1 Hz (20 pesan/detik) di 4 koridor jalan nyata OSRM (SBY–Malang, SBY–Probolinggo, SBY–Jombang, SBY–Tuban).
  • Dual-Path Pipeline: Jalur cepat Spark Structured Streaming (window 1m/15m & alert instan) dan jalur batch Apache Airflow + Pandas (Star Schema 7 hari & audit Data Quality).
  • 100% Lokal & Reprodusibel: Berjalan dengan 1 perintah Docker Compose (14 layanan: 12 persisten + 2 one-shot) di RAM 2,8 GiB.
  ```
- **Visual:** Ilustrasi logistik conveyor bawaan template.
- **Catatan Pembicara:** Jelaskan masalah bisnis ekspedisi (pemantauan posisi + keamanan BBM real-time vs evaluasi performa pengemudi 7 hari) dan pemenuhan seluruh ketentuan skala minimal dari `TOPIK-4.md`.

---

## SLIDE 3 — Arsitektur Pipeline End-to-End (14 Layanan)
- **Judul:** `ARSITEKTUR END-TO-END (14 LAYANAN)`
- **Visual Kiri (Diunggah ke Canva):** `docs/arsitektur.png` (Diagram Arsitektur Lengkap 4 Jalur).
- **3 Poin Kanan:**
  1. **Jalur 1 — Real-Time Streaming:** `Simulator 1 Hz` → `Mosquitto MQTT (QoS 1)` → `mqtt-bridge (Manual ACK)` → `Apache Kafka KRaft 3.9` → `PySpark 3.5.3 Structured Streaming` (watermark 120 detik, window 1m/15m, deteksi signature & alert BBM diam).
  2. **Jalur 2 — Raw Archive & Master Data:** `raw-writer` mengarsipkan seluruh JSON mentah ke `MongoDB 7.0` (`159.538` dokumen, `0` invalid, unique index topic/partition/offset), sementara `MySQL 8.0` menyimpan 5 tabel master (`20` truk, `20` sopir, `4` rute, `20` penugasan, `8` threshold).
  3. **Jalur 3 & 4 — Batch Warehouse & Serving:** `Apache Airflow 2.10.5` (`fleet_daily` 01:00 WIB + Pandas ETL per-chunk 5.000) memuat `PostgreSQL 16` Star Schema 7 hari secara idempoten dan disajikan ke `Flask Command Center` (`http://localhost:5000`, 13 API + peta SVG offline).
- **Catatan Pembicara:** Jelaskan alur data dari kiri ke kanan menggunakan diagram arsitektur, tekankan pemisahan tanggung jawab MongoDB (raw) vs MySQL (master) vs PostgreSQL (warehouse/serving).

---

## SLIDE 4 — Implementasi Kode Inti (Step-by-Step)
- **Judul:** `IMPLEMENTASI KODE INTI PIPELINE`
- **Visual Atas (3 Kartu Kode Asli Diunggah ke Canva):**
  - Kartu 1: `docs/slide-code-ingest.png` (`app/mqtt_to_kafka.py` & `app/backfill.py`)
  - Kartu 2: `docs/slide-code-spark.png` (`app/spark_stream.py`)
  - Kartu 3: `docs/slide-code-etl.png` (`dags/fleet_daily.py` & `docker-compose.yml`)
- **3 Kolom Penjelasan Bawah:**
  - **Kolom 1 — Ingestion & Fast Backfill:** `mqtt_to_kafka.py` memakai *manual ACK* MQTT hanya setelah `KafkaProducer` mengonfirmasi penyimpanan (*at-least-once*). `backfill.py` memakai `insert_many(..., ordered=False)` dengan toleransi duplikat kode `11000` sehingga 50× lebih cepat dan idempoten.
  - **Kolom 2 — Spark Streaming & State BBM:** `spark_stream.py` mengolah stream Kafka dengan `withWatermark("event_time", "120 seconds")`, tumbling window `1m` & `15m`, serta deteksi stateful penurunan BBM `>10%` saat truk diam (`<2 km/j`, geser `<=20 m`, durasi `<=5 menit`).
  - **Kolom 3 — Airflow ETL, DQ, & Docker:** `fleet_daily.py` mendeteksi 4 jenis data kotor tanpa membaca ledger + retry koneksi PyMySQL. `docker-compose.yml` menerapkan MySQL 8 TCP healthcheck (`--protocol=TCP`) & startup bertahap agar stabil di RAM 2,8 GiB.
- **Catatan Pembicara:** Tunjukkan potongan kode inti yang benar-benar berjalan di proyek — jelaskan mengapa tiap desain dipilih untuk reliabilitas data.

---

## SLIDE 5 — 4 Koridor Jalan Nyata OSRM & Live Dashboard
- **Judul:** `PETA 4 KORIDOR & LIVE DASHBOARD`
- **Visual Kiri (Diunggah ke Canva):** `docs/dashboard-live.png` (Tampilan Live Web Command Center `http://localhost:5000`).
- **Isi Kotak Kanan:**
  ```text
  • 4 Koridor Jalan Nyata Jawa Timur (OSRM + Douglas-Peucker 25 m):
    1. RTE-SBY-MLG (Surabaya–Malang · 88,1 km)
    2. RTE-SBY-PBL (Surabaya–Probolinggo · 102,6 km)
    3. RTE-SBY-JBG (Surabaya–Jombang · 84,5 km)
    4. RTE-SBY-TBN (Surabaya–Tuban · 93,6 km)

  • Simulator Deterministik (`SIMULATOR_SEED=42`): menyisipkan 4 anomali terkontrol (missing 1%, duplicate 1%, gps_jump 1%, out_of_order 2%) ke jalur utama & mencatat ground-truth di `injection-ledger.jsonl`.
  • Dashboard Flask Offline SVG (`http://localhost:5000`): menampilkan 20 truk bergerak live (Fresh <= 10s), filter rute/status, feed alert BBM, tabel DQ, & peringkat 20 pengemudi — 100% tanpa API peta berbayar.
  ```
- **Catatan Pembicara:** Soroti tampilan web `http://localhost:5000` (juga tersedia versi preview statis publik di `https://tugas-akhir-pid.vercel.app`) dan jelaskan mengapa peta dibangun memakai SVG lokal berbasis polyline OSRM agar tidak perlu API key Google Maps/Mapbox.

---

## SLIDE 6 — Data Warehouse Star Schema (PostgreSQL 16)
- **Judul:** `DATA WAREHOUSE STAR SCHEMA`
- **Visual Tengah (Diunggah ke Canva):** `docs/star-schema.png` (ERD Star Schema 5 Dimensi + 5 Fakta + 3 Audit DQ).
- **Kolom Kiri (Dimensi & Idempotensi):**
  ```text
  5 TABEL DIMENSI
  • dim_vehicle (20 truk, plat, tangki 300–380 L)
  • dim_driver (20 sopir, SCD Tipe 1)
  • dim_route (4 koridor Jawa Timur)
  • dim_date / dim_time (WIB UTC+7)
  • dim_location (grid spasial ~11 m)

  IDEMPOTENT UPSERT
  Seluruh pemuatan memakai ON CONFLICT DO UPDATE; aman di-rerun Airflow tanpa duplikasi data.
  ```
- **Kolom Kanan (Fakta, Audit DQ, & Rumus):**
  ```text
  5 TABEL FAKTA (7 HARI)
  • fact_telematics: 142.499 event valid
  • fact_trip: 140 trip (63.194,09 km)
  • fact_driving_events: harsh & overspeed
  • fact_fuel_alerts: 21 alert BBM diam
  • fact_driver_daily: 140 baris skor 0–100

  3 TABEL AUDIT DQ
  dq_runs, dq_rule_metrics, dq_audit (reconciled 100% tanpa hitung ganda via DISTINCT ON).
  ```
- **Catatan Pembicara:** Jelaskan grain masing-masing tabel fakta, penggunaan surrogate key vs natural key, dan isolasi penurunan BBM saat berhenti ke `fact_fuel_alerts`.

---

## SLIDE 7 — Data Quality 100% & Tantangan Signature Topik 4B
- **Judul:** `DATA QUALITY 100% & TANTANGAN SIGNATURE`
- **3 Baris Badge & Penjelasan:**
  - **Badge 1:** `DQ 100%`
    > **4 Aturan Data Quality Terverifikasi (7.055 Gangguan · 0 FP · 0 FN):** `duplicate` (`1.408/1.408`), `gps_jump` >160 km/j (`1.438/1.438`), `missing` sensor (`1.395/1.395`), dan `out_of_order` mundur waktu (`2.814/2.814`) mencapai **Precision 100,00% & Recall 100,00%** tanpa membaca ledger saat deteksi.
  - **Badge 2:** `Skor 0–100`
    > **Deteksi Perilaku & Peringkat 20 Pengemudi:** Bobot penalti *harsh braking* (`<-3,5 m/s²`, ×3), *harsh acceleration* (`>3,0 m/s²`, ×2), dan *overspeed* (`>90,0 km/j`, ×1) per 100 km menghasilkan peringkat objektif: terbaik **`DRV-007` (100,00)** hingga terburuk **`DRV-020` (53,12)**.
  - **Badge 3:** `21 Alert BBM`
    > **Deteksi Anomali Penurunan BBM Saat Diam:** Penurunan BBM **`>10%`** saat kendaraan berhenti (`<=5 menit`, geser `<=20 m`) terdeteksi real-time oleh Spark & batch oleh Airflow (`21` episode pada `TRK-001`, `TRK-006`, `TRK-014`) dan dipisahkan dari metrik efisiensi **`3,40 km/L`**.
- **Catatan Pembicara:** Tegaskan rumus matematika skor pengemudi `max(0, 100 - 100*(3*N_brake + 2*N_accel + N_over)/D_km)` dan alasan isolasi alert BBM diam.

---

## SLIDE 8 — Verifikasi Terminal VS Code & 22/22 Pengujian Otomatis
- **Judul:** `VERIFIKASI VS CODE & 22/22 TESTS`
- **Visual Kiri (Diunggah ke Canva):** `docs/verifikasi-pipeline.png` (Output Aktual 6 Tahap `scripts/run_demo_vscode.sh` — 0 Error).
- **2 Checklist Kanan:**
  - **Checklist 1 — 1 Perintah Verifikasi (`bash scripts/run_demo_vscode.sh`):**
    > Seluruh **14 layanan Docker Compose** berjalan sehat (`12 Up healthy` + `backfill` & `airflow-init` `Exited (0)`), serta **`Ran 22 tests in 0.083s — OK`** (10 unit test domain + 12 test ETL/DQ/API/kontrak, **0 gagal, 0 error, 0 skip**).
  - **Checklist 2 — Bukti End-to-End 6 Tahap Terlog Otomatis (`docs/evidence/`):**
    > MongoDB `159.538` dokumen (`0` invalid), Spark `1m: 340` & `15m: 40` baris + signature + fuel alerts, MySQL `20/20/4/20/8`, Airflow `metadatabase & scheduler healthy` (`fleet_daily` aktif), Star Schema `7 hari / 140 baris`, serta API `/api/health`, `/api/dq-summary`, `/api/summary` HTTP 200 OK.
- **Catatan Pembicara:** Jelaskan bahwa dosen atau siapa pun cukup menjalankan `bash scripts/run_demo_vscode.sh` untuk memverifikasi seluruh 6 tahap secara otomatis dan tersimpan di `docs/evidence/`.

---

## SLIDE 9 — 3 Temuan Analitik 7 Hari & Perbaikan Kendala Nyata
- **Judul:** `TEMUAN ANALITIK & ENGINEERING FIX`
- **Visual Kiri (Diunggah ke Canva):** `docs/chart-temuan-7hari.png` (Grafik Batang Nyata Skor Pengemudi vs Efisiensi BBM 7 Hari + KPI Ringkasan).
- **2 Kotak Oranye Kanan:**
  - **Kotak Atas — 3 Temuan Operasional Berbasis Data (7 Hari):**
    > 1) **Disparitas Keselamatan:** Skor pengemudi terentang dari `100,00` (`DRV-007`, `DRV-003`) hingga `53,12` (`DRV-020`, `1.337` poin penalti). 2) **Korelasi Agresif vs Boros BBM:** Gaya mengemudi agresif memboroskan BBM hingga **48,1%** (`4,68 km/L` vs `2,43 km/L`). 3) **Isolasi 21 Episode BBM Diam:** Mencegah distorsi efisiensi armada `3,40 km/L`.
  - **Kotak Bawah — Hardening Kendala Nyata (RAM 2,8 GiB):**
    > Mengatasi 12 kendala integrasi nyata: penggantian `UpdateOne` → `insert_many` (50× lebih cepat, nol `_OperationCancelled`), healthcheck TCP MySQL 8 (`--protocol=TCP`), startup bertahap bebas OOM, eliminasi `2.604` FP `gps_jump` saat `out_of_order`, dan `DISTINCT ON` DQ tanpa hitung ganda.
- **Catatan Pembicara:** Jelaskan bahwa grafik di kiri berasal 100% dari query PostgreSQL Star Schema, bukan angka karangan, serta tekankan kedalaman troubleshooting teknis tim.

---

## SLIDE 10 — Kolaborasi Tim (9 GitHub Issues F01–F09) & Akses Live
- **Judul:** `KOLABORASI TIM & AKSES REPOSITORI`
- **Badge 1:** `3 Anggota · 9 Tiket`
  > **Pembagian Beban Merata (30 Poin / Anggota · GitHub Issues `#1`–`#9`):**
  > • **Bimo Satrio (`@bimskuy1205`) — `F01–F03`:** Docker Compose 14 layanan, Simulator 20 truk, MQTT/Kafka/MongoDB, Laporan Akhir, Video Demo.
  > • **Shelly Pasaribu (`@shellyayanoya`) — `F04–F06`:** Master Data MySQL, Star Schema PostgreSQL, Spark Streaming & Signature, Finalisasi Slide PPT.
  > • **Vico Andhika Pratama (`@vychoophy`) — `F07–F09`:** ETL Pandas & 4 Aturan DQ, Validasi Airflow DAG `fleet_daily`, Smoke Test Dashboard & 22 Tests.
- **Badge 2:** `Akses & Demo`
  > • **GitHub Repo:** `https://github.com/bimskuy1205/Tugas_Akhir_PID` (commit `30730e4`)
  > • **Demo Lokal Docker:** Dashboard `http://localhost:5000` · Airflow `http://localhost:8080`
  > • **Live Preview Publik (Vercel):** `https://tugas-akhir-pid.vercel.app`
  > • **Skrip Uji 1-Klik:** `bash scripts/run_demo_vscode.sh` (VS Code / Linux / WSL)
- **Visual Kanan:** Ilustrasi forklift bawaan template Canva.
- **Catatan Pembicara:** Tunjukkan pemerataan kontribusi 3 anggota lengkap dengan 9 GitHub Issues yang sudah ter-assign, plus alamat repo dan preview Vercel.

---

## SLIDE 11 — Penutup & Sesi Demo Live / Tanya Jawab
- **Judul Utama:** `TERIMA KASIH`
- **Subjudul:**
  ```text
  Siap Demo Live Terminal VS Code & Tanya Jawab — Kelompok PID Topik 4B
  Bimo Satrio · Shelly Pasaribu · Vico Andhika Pratama (Kelas PID-C · FILKOM UB)
  https://github.com/bimskuy1205/Tugas_Akhir_PID | https://tugas-akhir-pid.vercel.app
  ```
- **Visual:** Ilustrasi truk logistik penutup bawaan template Canva.
- **Catatan Pembicara:** Tutup presentasi dengan ajakan sesi demo langsung di VS Code Terminal (`http://localhost:5000` & `http://localhost:8080`) serta tanya jawab kode per anggota.
