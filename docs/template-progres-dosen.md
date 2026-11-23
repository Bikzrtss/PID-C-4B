# Naskah & Template Laporan Progres Mingguan ke Dosen — PID Topik 4B (Truk Logistik)

Dokumen ini berisi **naskah siap pakai** untuk pelaporan progres mingguan kepada dosen pengampu mata kuliah Pengolahan dan Integrasi Data (PID) dari **Minggu 1 (W1 Proposal)**, **Minggu 3 (W3 Checkpoint 1)**, **Minggu 5 (W5 Checkpoint 2)**, hingga **Minggu 6 (W6 Final)** berdasarkan hasil eksekusi nyata sistem pada repositori [https://github.com/bimskuy1205/Tugas_Akhir_PID](https://github.com/bimskuy1205/Tugas_Akhir_PID).

---

## 1. Naskah Progres Lengkap (Jika Melaporkan Seluruh Capaian Sekaligus Minggu Ini)

> **Selamat pagi/siang/sore Bapak Dosen,**
>
> izin melaporkan progres Proyek Akhir Pengolahan dan Integrasi Data (PID) kelompok kami (**Kelas PID-C, Topik 4 Varian B — Fleet Telematics Truk Logistik**).
>
> Kami telah mengikuti alur pengerjaan mulai dari telaah dokumen (*grill with docs*), pembekuan spesifikasi teknis (`spec.md`), pemecahan 12 tiket berimbang 30 poin per anggota (`tickets/T01..T12`), implementasi berbasis TDD (`tests/test_domain.py`, 10/10 *unit & acceptance test* lulus), *code review* silang (`docs/code-review.md`), hingga *retrospective* (`docs/retro.md`).
>
> **Ringkasan Bukti Teknis & Angka Aktual Run:**
> 1. **Infrastruktur & Skala (Tiket T01–T02 — Anggota A / Bimo Satrio):**
>    Seluruh 12 layanan berjalan 100% lokal di Docker Compose (`mqtt`, `kafka` KRaft 3.9, `mongo` 7.0, `mysql` 8.0, `postgres` 16, `mqtt-bridge`, `raw-writer`, `backfill`, `simulator`, `spark` 3.5.3, `airflow-scheduler/webserver` 2.10.5, dan `dashboard` Flask). Simulator membangkitkan **20 truk logistik (`TRK-001` s/d `TRK-020`)** dengan laju *live* **1 pesan/detik/truk (20 pesan/detik)** di atas **4 koridor jalan nyata Jawa Timur** hasil geometri OSRM/OpenStreetMap (`Surabaya–Malang 88,1 km`, `Surabaya–Probolinggo 102,6 km`, `Surabaya–Jombang 84,5 km`, `Surabaya–Tuban 93,6 km`).
> 2. **Ingestion & Arsip Mentah (Tiket T03 — Anggota A):**
>    Bridge MQTT–Kafka menggunakan QoS 1 dengan *manual acknowledgment* setelah konfirmasi Kafka (`telematics.raw`). Consumer `raw-writer` menyimpan payload mentah ke MongoDB `raw_events` dengan *unique compound index* `(source.topic, source.partition, source.offset)` serta mengarantina JSON rusak ke `raw_invalid`.
> 3. **Spark Structured Streaming & Tantangan Signature (Tiket T05–T06 — Anggota B):**
>    Spark memproses stream dengan *watermark* **120 detik**, menghasilkan agregat *tumbling window* **1 menit dan 15 menit** (kecepatan rata-rata serta jumlah truk bergerak vs berhenti secara eksklusif berdasarkan `max_by(speed_kmh, event_time)`), mendeteksi *harsh braking* (`accel_ms2 < -3.5`), *harsh acceleration* (`> 3.0`), *overspeed* (`> 90.0 km/jam`), serta mendeteksi dugaan kehilangan BBM saat kendaraan berhenti (`fuel_l` turun `> 10%` dalam window `<= 5 menit` dengan `speed <= 1 km/jam`, perpindahan `<= 30 m`, gap `<= 10 detik`).
> 4. **Batch ETL Pandas, Data Quality, Airflow, & Star Schema 7 Hari (Tiket T04, T07–T08 — Anggota B & C):**
>    Pada backfill 7 hari penuh (`2026-11-17` s/d `2026-11-23`, seed `42`), diekstraksi **148.128 dokumen raw** (`146.720` event dasar + `1.408` pesan duplikat) per *chunk* 5.000 dokumen. Hasil evaluasi detektor terhadap `injection-ledger.jsonl` di tabel `dq_rule_metrics` mencapai **Precision 100,00% dan Recall 100,00% (0 False Positive, 0 False Negative)**:
>    - `missing`: Disisipkan **1.395**, Tertangkap **1.395** (TP = 1.395, FP = 0, FN = 0) — ditandai `missing_sensor`.
>    - `duplicate`: Disisipkan **1.408**, Tertangkap **1.408** (TP = 1.408, FP = 0, FN = 0) — dideduplikasi (`duplicate_excluded`).
>    - `gps_jump` (`> 160 km/jam`): Disisipkan **1.438**, Tertangkap **1.438** (TP = 1.438, FP = 0, FN = 0) — dikarantina.
>    - `out_of_order`: Disisipkan **2.814**, Tertangkap **2.814** (TP = 2.814, FP = 0, FN = 0) — dikarantina.
>    Sebanyak **142.499 sampel valid** dimuat secara idempoten (`ON CONFLICT DO UPDATE`) ke *Star Schema* PostgreSQL (`dim_vehicle`, `dim_driver`, `dim_route`, `dim_date`, `dim_location`, `fact_telematics`, `fact_trip`, `fact_driving_events`, `fact_fuel_alerts`, `fact_driver_daily`).
> 5. **Temuan Warehouse 7 Hari & Dashboard Flask (Tiket T09, T11–T12 — Anggota B & C):**
>    - **Pengemudi Terbaik 7 Hari:** `DRV-007` (Rizky Pratama — `TRK-007`, Koridor `RTE-SBY-JBG`, Jarak `3.442,60 km`, 0 pelanggaran, **Skor 100,00/100**, efisiensi **4,49 km/L**) bersama `DRV-011` (`3.442,22 km`, Skor `100,00`) dan `DRV-003` (`3.440,48 km`, Skor `100,00`, efisiensi **4,68 km/L**).
>    - **Pengemudi Terburuk 7 Hari:** `DRV-020` (Darmawan Putra — `TRK-020`, Koridor `RTE-SBY-TBN`, Jarak `2.851,89 km`, 223 braking, 222 acceleration, 224 overspeed, penalti `46,88 poin/100 km`, **Skor 53,12/100**, efisiensi **2,43 km/L**) diikuti `DRV-001` (Budi Santoso — `TRK-001`, **Skor 56,36/100**, efisiensi **2,72 km/L**).
>    - **Alert Kehilangan BBM Saat Berhenti:** Terdeteksi **21 episode** kehilangan BBM (`-12,04%` s/d `-12,06%` dalam 30 detik berhenti) pada `TRK-001`, `TRK-006`, dan `TRK-014` selama 7 hari, yang berhasil dipisahkan sehingga tidak merusak metrik konsumsi `km/L` bergerak.
>
> Seluruh kode, dokumentasi, tiket, laporan, dan panduan reproduksi telah kami unggah ke repositori GitHub: **https://github.com/bimskuy1205/Tugas_Akhir_PID**.

---

## 2. Naskah Progres Per Milestone (W1, W3, W5, W6)

### A. Milestone Minggu 1 (W1 Proposal — Bobot 7 Poin)
- **Item yang Diperiksa Dosen:** (1) Diagram arsitektur, (2) Daftar perangkat & skema pesan, (3) Pembagian peran, (4) Varian yang dikerjakan (4B Truk Logistik).
- **Naskah Penyampaian (3 Menit):**
  > "Kelompok kami mengerjakan **Topik 4 Varian B (Truk Logistik)**. Kami telah merampungkan tahap `/grill-with-docs`, menyusun spesifikasi kontrak teknis di `spec.md`, serta membaginya menjadi 12 tiket di `tickets/` dengan beban setara **30 poin per anggota** (Anggota A: Compose, Simulator, Ingestion, Reproduksi; Anggota B: Master MySQL, Star Schema PostgreSQL, Spark Streaming, Signature & Analisis; Anggota C: Pandas ETL/DQ, Airflow DAG, Dashboard Flask, & Paket Akhir). Diagram arsitektur (`docs/arsitektur.png`) dan Star Schema (`docs/star-schema.png`) sudah memetakan 20 truk (`TRK-001`..`TRK-020`) pada 4 koridor jalan nyata Jawa Timur dengan skema pesan JSON bertimestamp UTC dan zona analisis `Asia/Jakarta`."

### B. Milestone Minggu 3 (W3 Checkpoint 1 — Bobot 8 Poin)
- **Item yang Diperiksa Dosen:** (1) Simulator publish ke MQTT $\rightarrow$ Kafka, (2) Spark streaming menghasilkan agregat *windowed*, (3) Data mentah masuk MongoDB.
- **Naskah Penyampaian & Perintah Demo Live:**
  > "Pada Checkpoint 1 (W3), jalur ingesti dan *stream processing* sudah aktif penuh. Simulator menerbitkan 20 pesan/detik ke Mosquitto MQTT (`fleet/+/telemetry`, QoS 1), diteruskan oleh `mqtt-bridge` ke Kafka topic `telematics.raw` dengan *manual ACK*, lalu dikonsumsi secara paralel oleh `raw-writer` ke MongoDB `raw_events` dan oleh Spark Structured Streaming ke PostgreSQL `realtime_windows` (1 & 15 menit) serta `realtime_latest`."
  - **Perintah bukti langsung di terminal:**
    ```bash
    docker compose ps
    curl http://localhost:5000/api/latest
    curl http://localhost:5000/api/window-kpis
    ```

### C. Milestone Minggu 5 (W5 Checkpoint 2 — Bobot 10 Poin)
- **Item yang Diperiksa Dosen:** (1) Airflow DAG menjalankan ETL dengan data quality, (2) Warehouse star schema terisi, (3) Dashboard real-time dan historis, (4) Tantangan signature berjalan.
- **Naskah Penyampaian & Perintah Demo Live:**
  > "Pada Checkpoint 2 (W5), DAG `fleet_daily` dan backfill 7 hari telah mengisi seluruh 5 tabel dimensi dan 5 tabel fakta/view di PostgreSQL (`142.499` baris `fact_telematics`, `140` baris `fact_trip` & `fact_driver_daily`). Keempat aturan Data Quality (`missing`, `duplicate`, `gps_jump`, `out_of_order`) dievaluasi terhadap `injection-ledger.jsonl` dengan Precision 100% dan Recall 100%. Tantangan signature (episode *harsh braking/acceleration/overspeed*, skor pengemudi 7 hari, dan alert kehilangan BBM $> 10\%$ saat berhenti) tampil secara *live* maupun historis di Dashboard Flask `http://localhost:5000`."
  - **Perintah bukti langsung di terminal:**
    ```bash
    curl http://localhost:5000/api/dq-summary
    curl http://localhost:5000/api/driver-ranking
    curl http://localhost:5000/api/fuel-alerts
    curl http://localhost:5000/api/fuel-economy
    ```

### D. Milestone Minggu 6 (W6 Final — Sistem Final 40 Poin + Laporan/Demo 20 Poin + Individu 15 Poin)
- **Item yang Diperiksa Dosen:** (1) Demo penuh $\le 5$ menit, (2) Laporan lengkap (`laporan.md` & `.docx`), (3) Slide (`slides.pdf`) & tautan video demo (`video-demo.link`), (4) Refleksi individu (`refleksi/*.md`) & tanya jawab komponen.
- **Checklist Sebelum Menghadap Dosen:**
  1. Pastikan `docker compose ps` menampilkan seluruh layanan aktif/healthy.
  2. Buka `http://localhost:5000` (Dashboard Flask) dan `http://localhost:8080` (Airflow UI).
  3. Siapkan `deliverables/Laporan_PID_4B.docx`, `slides.pdf`, dan berkas refleksi masing-masing anggota di `refleksi/`.
