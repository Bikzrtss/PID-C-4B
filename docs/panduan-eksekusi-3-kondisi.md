# Panduan Eksekusi 3 Kondisi (Status Verifikasi, Eksekusi Mandiri Bimo, & Kolaborasi Tim 3 Orang) — PID Topik 4B

Dokumen ini memandu tiga skenario pelaksanaan proyek secara terstruktur:
1. **Kondisi 1 — Status Verifikasi Sistem Saat Ini (100% Berjalan & Teruji):** Apa saja yang sudah selesai dibangun, diuji, dan dibuktikan pada stack Docker Compose lokal.
2. **Kondisi 2 — Langkah Eksekusi Mandiri untuk Bimo Satrio (di Laptop Utama):** Urutan perintah lengkap dari menyalakan Docker, memverifikasi ke-12 layanan, mengecek dashboard, hingga mengunggah ke GitHub.
3. **Kondisi 3 — Langkah Kolaborasi & Pembagian Tugas dengan 2 Rekan Tim (Anggota B & Anggota C):** Cara kedua rekan menjalankan bagian kode Python/SQL masing-masing, melakukan commit Git individu, dan bersiap untuk presentasi/tanya-jawab dosen.

---

## Kondisi 1 — Status Verifikasi Sistem Saat Ini

Seluruh 6 tahap pengerjaan sesuai instruksi dosen (`1. Grill with docs -> 2. To spec -> 3. To tickets -> 4. Implement (TDD) -> 5. Code review -> 6. Retro`) telah selesai dilaksanakan dan diverifikasi pada mesin pengujian:

| Komponen / Kriteria | Status Aktual | Bukti Verifikasi Nyata |
| :--- | :--- | :--- |
| **Unit & Acceptance Tests (`tests/test_domain.py`)** | **LULUS (10/10 OK)** | `python -m unittest discover -s tests -v` lulus 10 tes dalam `0,05 detik` (kontrak JSON, seed, zona waktu WIB, batas ketat `-3.5 / 3.0 / 90.0`, skor `A06`, dua mode BBM `A07`, 4 koridor Jawa Timur). |
| **Stack Docker Compose (`docker-compose.yml`)** | **AKTIF & SEHAT** | 12 layanan berjalan lokal tanpa cloud berbayar (`mqtt`, `kafka` KRaft, `mongo`, `mysql`, `postgres`, `mqtt-bridge`, `raw-writer`, `backfill`, `simulator`, `spark`, `airflow`, `dashboard`). |
| **Backfill Historis 7 Hari (`app/backfill.py`)** | **TERISI PENUH (7 Hari)** | `146.720` event dasar + `1.408` pesan duplikat (`148.128` dokumen di MongoDB `raw_events`) untuk 7 tanggal (`2026-11-17` s/d `2026-11-23`), menghasilkan `142.499` baris valid di `fact_telematics`, `140` baris di `fact_trip`, dan `140` baris di `fact_driver_daily`. |
| **Rekonsiliasi 4 Jenis Data Kotor (`dags/fleet_daily.py`)** | **PRECISION 100% · RECALL 100%** | `missing`: 1.395/1.395 · `duplicate`: 1.408/1.408 · `gps_jump`: 1.438/1.438 · `out_of_order`: 2.814/2.814 (`0 False Positive`, `0 False Negative`). |
| **Tantangan Signature 4B (`app/spark_stream.py` & Warehouse)** | **TERDETEKSI LIVE & HISTORIS** | Peringkat 20 pengemudi 7 hari terisi lengkap (Terbaik: `DRV-007` Rizky Pratama skor `100,00`; Terburuk: `DRV-020` Darmawan Putra skor `53,12`) serta `21` episode kehilangan BBM saat berhenti (`> 10%` dalam 30 detik) pada `TRK-001`, `TRK-006`, `TRK-014`. |
| **Dashboard Flask (`app/dashboard.py`)** | **AKTIF (`localhost:5000`)** | Menampilkan peta SVG 4 koridor OSRM Jawa Timur + 20 marker truk secara offline, filter koridor/truk/status, 8 kartu KPI, window 1 & 15 menit, alert signature & BBM, leaderboard pengemudi 7 hari, tabel `km/L`, dan matriks DQ. |

---

## Kondisi 2 — Langkah Eksekusi Mandiri untuk Bimo Satrio

Jika Bimo ingin mendemokan atau menguji keseluruhan sistem sendiri dari laptopnya kapan saja:

1. **Buka PowerShell di folder proyek dan jalankan Unit Test:**
   ```powershell
   cd "C:\Users\ASUS\Documents\PID\Proyek_Akhir_PID_4B"
   python -m unittest discover -s tests -v
   ```
2. **Nyalakan Docker Compose (12 Layanan):**
   ```powershell
   Copy-Item .env.example .env -Force
   docker compose up --build -d
   docker compose ps
   ```
3. **Buka Dashboard Flask & Airflow Webserver:**
   - Dashboard Flask: [http://localhost:5000](http://localhost:5000)
   - Airflow Webserver: [http://localhost:8080](http://localhost:8080) (`admin` / `change-me-airflow-locally`)
4. **Jalankan Kueri Pembuktian Cepat di Terminal (Saat Demo ke Dosen):**
   ```powershell
   # Bukti 1: Cek kesehatan API & KPI Window 1/15 Menit
   (Invoke-WebRequest -UseBasicParsing http://localhost:5000/api/window-kpis).Content

   # Bukti 2: Cek Matriks Data Quality (Precision 100%, Recall 100%)
   (Invoke-WebRequest -UseBasicParsing http://localhost:5000/api/dq-summary).Content

   # Bukti 3: Cek Peringkat Pengemudi Terbaik & Terburuk 7 Hari
   (Invoke-WebRequest -UseBasicParsing http://localhost:5000/api/driver-ranking).Content
   ```

---

## Kondisi 3 — Langkah Kolaborasi & Pembagian Kerja untuk 3 Anggota

Ketika bekerja bertiga bersama **Rekan 1 (Anggota B)** dan **Rekan 2 (Anggota C)**:

### A. Tugas Bimo Satrio (Anggota A — Tiket `T01, T02, T03, T10`)
- **File yang Dijalankan & Dijelaskan:** `docker-compose.yml`, `app/routes_data.py`, `app/domain.py`, `app/simulator.py`, `app/backfill.py`, `app/mqtt_to_kafka.py`, `app/kafka_to_mongo.py`.
- **Apa yang Didemokan:** Menunjukkan `docker compose ps`, menjelaskan bagaimana simulator menggerakkan 20 truk di 4 koridor jalan nyata Jawa Timur dengan laju 1 pesan/detik/truk, menjelaskan *manual acknowledgment* di `mqtt_to_kafka.py`, dan menunjukkan dokumen mentah di MongoDB `raw_events`.

### B. Tugas Rekan 1 (Anggota B — Tiket `T04, T05, T06, T11`)
- **File yang Dijalankan & Dijelaskan:** `mysql/init/01-master.sql`, `postgres/init/02-warehouse.sql`, `app/spark_stream.py`, `tests/test_domain.py` (`test_driver_score_formula_and_distance_thresholds_a06` & `test_stopped_fuel_drop_modes_and_boundaries_a07`).
- **Apa yang Didemokan:** Menjelaskan tabel referensi MySQL (`vehicles`, `drivers`, `routes`, `thresholds`), menjelaskan *Spark Structured Streaming* (`withWatermark("event_time", "120 seconds")`, tumbling window 1 & 15 menit dengan `max_by(speed_kmh, event_time)`), menjelaskan *state machine* `fuel_monitor_state` untuk deteksi kehilangan BBM $> 10\%$ saat berhenti $\le 5$ menit, serta menjalankan kueri SQL peringkat pengemudi terbaik (`DRV-007`, skor `100,00`) dan terburuk (`DRV-020`, skor `53,12`) selama 7 hari di PostgreSQL Star Schema.

### C. Tugas Rekan 2 (Anggota C — Tiket `T07, T08, T09, T12`)
- **File yang Dijalankan & Dijelaskan:** `dags/fleet_daily.py`, `app/dashboard.py`, `tests/test_domain.py` (`test_injections_do_not_leak_ground_truth_into_payload`), `laporan.md`, `slides.pdf`.
- **Apa yang Didemokan:** Menjelaskan penjadwalan Airflow DAG `fleet_daily` (`0 1 * * *` zona waktu `Asia/Jakarta`), menjelaskan pemrosesan batch Pandas per *chunk* 5.000 dokumen, menjelaskan cara deteksi 4 jenis data kotor (`missing`, `duplicate`, `gps_jump > 160 km/jam`, `out_of_order`) beserta evaluasi Precision & Recall 100% terhadap `injection-ledger.jsonl`, membuktikan idempotensi `ON CONFLICT DO UPDATE` saat rerun DAG, serta memandu tur visualisasi pada Dashboard Flask `http://localhost:5000`.
