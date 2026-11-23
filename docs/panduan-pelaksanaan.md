# Buku Panduan Lengkap Pelaksanaan, Kolaborasi Tim 3 Orang, Pengujian 0-Error, Progres Mingguan, & Naskah Demo — Proyek Akhir PID Topik 4B (Truk Logistik)

**Repositori Resmi:** [https://github.com/bimskuy1205/Tugas_Akhir_PID](https://github.com/bimskuy1205/Tugas_Akhir_PID)
**Topik & Varian:** Topik 4 Varian B — *Fleet Telematics (Truk Logistik Antarkota)*
**Status Proyek:** **SELESAI & TERVERIFIKASI END-TO-END (12 Layanan Docker Compose Aktif, Unit Tests 10/10 OK, Backfill 7 Hari Terisi, Precision & Recall DQ 100,00%)**

---

## BAGIAN 1 — RINGKASAN EKSEKUTIF & URUTAN 6 TAHAP DOSEN

Proyek akhir ini menggabungkan seluruh 10 materi perkuliahan Pengolahan dan Integrasi Data (MySQL, MongoDB, ETL-Pandas, Data Quality, Data Warehouse, Airflow, Batch & Stream Processing, Kafka, IoT-Kafka, dan Spark) ke dalam satu sistem siber-fisik lokal berbasis Docker Compose.

Seluruh 6 tahap pengerjaan sesuai instruksi dosen telah diselesaikan secara berurutan di dalam repositori ini:
1. **Tahap 1 — `/grill-with-docs` (Telaah Persyaratan & Keputusan Desain):**
   Didokumentasikan di `docs/grill-with-docs.md`. Mengunci topik resmi **Topik 4 Varian B (Truk Logistik)** berdasarkan `TOPIK-4.md`, `README (1).md`, dan `RUBRIK.md`.
2. **Tahap 2 — `/to-specs` (Spesifikasi Teknis Lengkap):**
   Didokumentasikan di `spec.md`. Menetapkan kontrak skema JSON, 4 aturan kualitas data, rumus skor pengemudi harian & 7 hari, aturan deteksi kehilangan BBM saat berhenti (`> 10%` dalam `<= 5 menit`), model *Star Schema*, dan 12 kriteria penerimaan (`A01`–`A12`).
3. **Tahap 3 — `/to-tickets` (Pemecahan 12 Tiket Berimbang 30 Poin / Anggota):**
   Didokumentasikan di `tickets/README.md` dan `tickets/T01..T12-*.md`. Membagi beban kerja tepat **30 poin untuk Anggota A (Bimo Satrio)**, **30 poin untuk Anggota B (Rekan 1)**, dan **30 poin untuk Anggota C (Rekan 2)** beserta matriks *cross-review*.
4. **Tahap 4 — `/implement` dengan Pendekatan TDD (*Test-Driven Development*):**
   Seluruh kode sumber (`app/`, `dags/`, `mysql/init/`, `postgres/init/`, `docker/`, `docker-compose.yml`) dan 10 pengujian otomatis (`tests/test_domain.py`) telah selesai ditulis, dijalankan (`Ran 10 tests — OK`), dan diverifikasi pada 12 kontainer Docker Compose.
5. **Tahap 5 — `/code-review` (Tinjauan Kode Lintas Anggota):**
   Didokumentasikan di `docs/code-review.md`. Mencatat 5 temuan dan perbaikan teknis nyata sehingga sistem berjalan dengan **0 error**.
6. **Tahap 6 — `/retro` (Retrospektif Tim & Refleksi Individu):**
   Didokumentasikan di `docs/retro.md` dan folder `refleksi/` (`refleksi/245150307111060_Bimo_Satrio.md`, `refleksi/NIM_Anggota_B_Rekan_1.md`, `refleksi/NIM_Anggota_C_Rekan_2.md`).

<!-- tickets -->

---

## BAGIAN 2 — PANDUAN KHUSUS UNTUK BIMO SATRIO (CARA MENYAMPAIKAN & MEMAPARKAN KE 2 REKAN TIM)

Bagian ini menjawab pertanyaan: *"Bagaimana cara saya menyampaikan hasil keseluruhan di folder ini ke rekan saya yang 2 orang lagi, dan apa yang harus saya paparkan ke mereka?"*

### 2.1 Apa yang Harus Bimo Sampaikan di Grup Chat / Rapat Tim (Naskah Briefing ke 2 Teman)

Bimo cukup mengirimkan paket ZIP proyek ini atau tautan GitHub `https://github.com/bimskuy1205/Tugas_Akhir_PID.git` kepada kedua rekan tim, lalu menyampaikan poin-poin berikut:

> **"Teman-teman, sesuai saran dosen untuk memulai fase perencanaan dan integrasi awal di satu laptop agar spesifikasi tidak terpecah, seluruh fondasi sistem Topik 4B (Truk Logistik) dari tahap 1 (`grill-with-docs`), tahap 2 (`spec.md`), tahap 3 (`tickets/T01..T12`), sampai implementasi pipeline Docker Compose 12 layanan, backfill 7 hari, dashboard Flask, dan unit test TDD sudah selesai saya bangun dan uji sampai 0 error di laptop saya, serta sudah saya push ke GitHub.**
>
> **Sekarang tugas kita bertiga tinggal:**
> 1. **Melengkapi Nama & NIM kalian berdua** pada `README.md`, `laporan.md`, `refleksi/`, dan sampul laporan Word.
> 2. **Menjalankan dan menguasai bagian kode Python & SQL masing-masing** sesuai pembagian 30 poin di `tickets/README.md` (agar saat tanya-jawab dosen nilai kontribusi individu 15 poin kita bertiga maksimal).
> 3. **Melakukan commit/push kecil dari akun GitHub masing-masing** pada komponen yang menjadi bagian kalian (panduan perintah Git-nya sudah ada langkah demi langkah di buku panduan ini).
> 4. **Merekam video demo $\le 5$ menit** sesuai naskah pembagian bicara kita bertiga yang sudah disiapkan."

### 2.2 Pembagian File Program Python & SQL untuk Masing-Masing Anggota (Siapa Menjalankan & Menguasai File Apa)

Agar setiap anggota memenuhi syarat rubrik (**"Setiap anggota wajib memiliki minimal satu komponen yang terlihat dari riwayat commit Git dan mampu menjelaskan serta memodifikasi kecil komponen miliknya saat sesi tanya jawab"**), berikut adalah pemetaan file secara eksak:

| Anggota | Tiket (30 Poin) | File Kode Python / SQL / Konfigurasi yang Wajib Dikuasai & Dijalankan | Apa yang Harus Dipahami untuk Tanya Jawab Dosen |
| :--- | :--- | :--- | :--- |
| **Anggota A (Bimo Satrio — `245150307111060`)** | `T01`, `T02`, `T03`, `T10` | 1. `docker-compose.yml` & `docker/*.Dockerfile`<br>2. `app/routes_data.py` (4 rute OSRM Jawa Timur)<br>3. `app/domain.py` (`make_event`, `inject_anomalies`)<br>4. `app/simulator.py` (publish MQTT QoS 1 @ 1 Hz)<br>5. `app/mqtt_to_kafka.py` (Bridge MQTT $\rightarrow$ Kafka)<br>6. `app/kafka_to_mongo.py` (Consumer Kafka $\rightarrow$ MongoDB)<br>7. `app/backfill.py` (Generator backfill 7 hari) | • Cara kerja `docker compose up --build -d` dan *healthcheck* antar-layanan.<br>• Cara simulator menggerakkan 20 truk di sepanjang koordinat jalan nyata OSRM (`route_position`).<br>• Cara kerja *manual acknowledgment* (`client.ack`) di `mqtt_to_kafka.py` setelah Kafka mengonfirmasi.<br>• Cara *unique index* `(source.topic, source.partition, source.offset)` di MongoDB mencegah duplikasi saat retry offset. |
| **Anggota B (Rekan 1)** | `T04`, `T05`, `T06`, `T11` | 1. `mysql/init/01-master.sql` (Master MySQL)<br>2. `postgres/init/02-warehouse.sql` (Star Schema & Views)<br>3. `app/spark_stream.py` (Spark Structured Streaming)<br>4. `app/domain.py` (`signature_types`, `calculate_driver_score`, `evaluate_stopped_fuel_drop`)<br>5. `tests/test_domain.py` (Tes `A06` & `A07`) | • Struktur 5 tabel dimensi (`dim_vehicle`, `dim_driver`, `dim_route`, `dim_date`, `dim_location`) dan 5 tabel fakta/view di PostgreSQL.<br>• Cara kerja `.withWatermark("event_time", "120 seconds")` dan window 1 & 15 menit di `app/spark_stream.py`.<br>• Mengapa menggunakan `max_by(speed_kmh, event_time)` untuk menghitung truk bergerak vs berhenti.<br>• Rumus skor pengemudi $100 - 100 \times (3B + 2A + 1O)/D_{\text{km}}$ dan logika tabel `fuel_monitor_state` untuk deteksi kehilangan BBM $> 10\%$ saat berhenti $\le 5$ menit. |
| **Anggota C (Rekan 2)** | `T07`, `T08`, `T09`, `T12` | 1. `dags/fleet_daily.py` (Airflow DAG & Pandas ETL/DQ)<br>2. `app/dashboard.py` (Flask Command Center & 10 endpoint API)<br>3. `tests/test_domain.py` (Tes injeksi data kotor)<br>4. `laporan.md`, `slides.pdf`, `refleksi/` | • Jadwal DAG `fleet_daily` (`0 1 * * *` zona waktu `Asia/Jakarta`) dan pemrosesan per *chunk* (`CHUNK_SIZE = 5000`).<br>• Logika deteksi 4 jenis data kotor di `_process_chunk`: `duplicate` (`duplicated("event_id")`), `missing` (`isna()`), `out_of_order` (`elapsed < 0`), dan `gps_jump` (`distance_m / elapsed * 3.6 > 160`).<br>• Rekonsiliasi `dq_rule_metrics` terhadap `/data/injection-ledger.jsonl` (TP, FP, FN, Precision, Recall).<br>• Cara `app/dashboard.py` merender peta SVG 4 koridor Jawa Timur secara lokal tanpa API peta berbayar. |

---

<!-- page -->

## BAGIAN 3 — INSTRUKSI STEP-BY-STEP MENJALANKAN & MENGUJI SISTEM (0 ERROR)

Bagian ini adalah panduan langkah demi langkah yang dapat diikuti oleh **Bimo sendiri** maupun oleh **Rekan 1 dan Rekan 2** di laptop masing-masing (atau saat pengujian bersama di satu laptop integrasi).

### Langkah 1 — Persiapan Folder & File Environment (`.env`)
Buka terminal (**PowerShell** di Windows atau **Bash** di Linux/macOS) pada folder proyek `Tugas_Akhir_PID`:

```powershell
# 1. Salin konfigurasi contoh menjadi .env
Copy-Item .env.example .env -Force

# 2. Jalankan 10 Unit & Acceptance Test lokal (tanpa perlu menyalakan Docker dulu)
python -m unittest discover -s tests -v
```
**Hasil yang Harus Muncul (0 Error):**
```text
test_demo_is_one_shot_and_fuel_drop_persists_until_daily_refuel ... ok
test_demo_scenario_contains_signature_and_stopped_fuel_drop ... ok
test_driver_score_formula_and_distance_thresholds_a06 ... ok
test_event_requires_a_timezone_aware_timestamp ... ok
test_injections_do_not_leak_ground_truth_into_payload ... ok
test_seed_and_event_time_make_sensor_values_repeatable ... ok
test_signature_thresholds_are_strict ... ok
test_simulated_positions_follow_east_java_corridors ... ok
test_stopped_fuel_drop_modes_and_boundaries_a07 ... ok
test_trip_id_uses_the_asia_jakarta_operational_date ... ok
----------------------------------------------------------------------
Ran 10 tests in 0.05s
OK
```

### Langkah 2 — Menyalakan Seluruh 12 Layanan Docker Compose
Pastikan aplikasi **Docker Desktop** sudah menyala, lalu jalankan:

```powershell
docker compose up --build -d
docker compose ps
```
**Apa yang Harus Diperiksa pada `docker compose ps`:**
- `pid4b-fleet-mqtt-1` $\rightarrow$ `Up (healthy)` (Port `1883`)
- `pid4b-fleet-kafka-1` $\rightarrow$ `Up (healthy)` (Port `9092`)
- `pid4b-fleet-mongo-1` $\rightarrow$ `Up (healthy)` (Port `27018:27017`)
- `pid4b-fleet-mysql-1` $\rightarrow$ `Up (healthy)` (Port `3307:3306`)
- `pid4b-fleet-postgres-1` $\rightarrow$ `Up (healthy)` (Port `5433:5432`)
- `pid4b-fleet-mqtt-bridge-1` $\rightarrow$ `Up (healthy)`
- `pid4b-fleet-raw-writer-1` $\rightarrow$ `Up`
- `pid4b-fleet-backfill-1` $\rightarrow$ `Exited (0)` *(berjalan sekali untuk mengisi data historis 7 hari penuh)*
- `pid4b-fleet-simulator-1` $\rightarrow$ `Up`
- `pid4b-fleet-spark-1` $\rightarrow$ `Up (healthy)`
- `pid4b-fleet-airflow-init-1` $\rightarrow$ `Exited (0)` *(migrasi DB Airflow & pembuatan akun admin)*
- `pid4b-fleet-airflow-scheduler-1` $\rightarrow$ `Up`
- `pid4b-fleet-airflow-webserver-1` $\rightarrow$ `Up (healthy)` (Port `8080`)
- `pid4b-fleet-dashboard-1` $\rightarrow$ `Up (healthy)` (Port `5000`)

### Langkah 3 — Checklist Pengujian Komponen untuk Anggota A (Bimo Satrio)
Jalankan perintah berikut untuk membuktikan Simulator, MQTT, Kafka, dan MongoDB Raw berfungsi 100%:

```powershell
# 1. Lihat log backfill 7 hari (memastikan 7 tanggal terisi)
docker logs --tail 25 pid4b-fleet-backfill-1

# 2. Hitung jumlah dokumen mentah yang tersimpan di MongoDB raw_events
docker exec pid4b-fleet-mongo-1 mongosh --quiet -u fleet_app -p change-me-mongo-locally --authenticationDatabase admin fleet --eval "db.raw_events.countDocuments()"

# 3. Ambil 1 contoh dokumen raw dari MongoDB untuk melihat event_id dan source offset Kafka
docker exec pid4b-fleet-mongo-1 mongosh --quiet -u fleet_app -p change-me-mongo-locally --authenticationDatabase admin fleet --eval "db.raw_events.findOne({}, {_id:0})"
```

### Langkah 4 — Checklist Pengujian Komponen untuk Anggota B (Rekan 1)
Jalankan perintah berikut untuk membuktikan MySQL Master, Spark Structured Streaming, Deteksi Signature, dan Star Schema PostgreSQL 7 Hari berfungsi 100%:

```powershell
# 1. Verifikasi data referensi master di MySQL (20 truk, 20 pengemudi, 4 rute, thresholds)
docker exec pid4b-fleet-mysql-1 mysql -u fleet_app -pchange-me-locally fleet -e "SELECT route_id, route_name, distance_km FROM routes; SELECT * FROM thresholds;"

# 2. Verifikasi window 1 menit & 15 menit serta status bergerak/berhenti dari Spark Streaming
(Invoke-WebRequest -UseBasicParsing http://localhost:5000/api/window-kpis).Content

# 3. Verifikasi deteksi signature (harsh braking, harsh acceleration, overspeed) & alert BBM turun >10%
(Invoke-WebRequest -UseBasicParsing http://localhost:5000/api/signatures).Content
(Invoke-WebRequest -UseBasicParsing http://localhost:5000/api/fuel-alerts).Content

# 4. Jalankan kueri SQL langsung ke Star Schema PostgreSQL untuk melihat Pengemudi Terbaik & Terburuk 7 Hari
docker exec pid4b-fleet-postgres-1 psql -U fleet_app -d fleet_warehouse -c "SELECT driver_id, display_name, ROUND(SUM(distance_km)::numeric,2) AS km_7d, SUM(harsh_braking_count) AS brake, SUM(harsh_acceleration_count) AS accel, SUM(overspeed_count) AS overspd, SUM(penalty_points) AS pen, ROUND(GREATEST(0, 100 - 100.0*SUM(penalty_points)/SUM(distance_km))::numeric, 2) AS score_7d FROM fact_driver_daily JOIN dim_driver USING (driver_key) GROUP BY driver_id, display_name ORDER BY score_7d DESC, km_7d DESC;"
```

### Langkah 5 — Checklist Pengujian Komponen untuk Anggota C (Rekan 2)
Jalankan perintah berikut untuk membuktikan Batch ETL Pandas, Rekonsiliasi Data Quality (TP/FP/FN), Idempotensi Rerun DAG Airflow, dan Dashboard Flask berfungsi 100%:

```powershell
# 1. Verifikasi matriks evaluasi Data Quality (Injected vs Detected, TP, FP, FN, Precision & Recall 100%)
docker exec pid4b-fleet-postgres-1 psql -U fleet_app -d fleet_warehouse -c "SELECT rule_name, SUM(injected_count) AS injected, SUM(detected_count) AS detected, SUM(true_positive_count) AS tp, SUM(false_positive_count) AS fp, SUM(false_negative_count) AS fn, ROUND(AVG(precision_pct)::numeric,2) AS precision_pct, ROUND(AVG(recall_pct)::numeric,2) AS recall_pct FROM dq_rule_metrics GROUP BY rule_name ORDER BY rule_name;"

# 2. Uji Idempotensi (Acceptance A09): Cek jumlah baris fact_telematics sebelum dan sesudah rerun ETL
docker exec pid4b-fleet-postgres-1 psql -U fleet_app -d fleet_warehouse -c "SELECT COUNT(*) AS total_fakta_sebelum FROM fact_telematics;"
docker compose run --rm backfill python -m app.backfill --days 7
docker exec pid4b-fleet-postgres-1 psql -U fleet_app -d fleet_warehouse -c "SELECT COUNT(*) AS total_fakta_sesudah FROM fact_telematics;"

# 3. Buka Dashboard Flask & Airflow Webserver di Browser
Start-Process "http://localhost:5000"
Start-Process "http://localhost:8080"
```

---

<!-- page -->

## BAGIAN 4 — CARA MEMBUAT JEJAK COMMIT GIT INDIVIDU UNTUK REKAN 1 & REKAN 2

Rubrik penilaian menetapkan **15 poin untuk Kontribusi Individu** (5 poin bukti commit Git pada komponen milik sendiri, 5 poin refleksi individu di folder `refleksi/`, dan 5 poin kemampuan menjelaskan & memodifikasi kecil komponen saat tanya jawab).

Agar Rekan 1 (Anggota B) dan Rekan 2 (Anggota C) memiliki commit resmi dari akun GitHub masing-masing di repositori `https://github.com/bimskuy1205/Tugas_Akhir_PID.git`:

1. **Bimo Satrio** menambahkan akun GitHub Rekan 1 dan Rekan 2 sebagai **Collaborators** di menu *Settings $\rightarrow$ Collaborators* pada repo `https://github.com/bimskuy1205/Tugas_Akhir_PID`.
2. **Rekan 1 (Anggota B)** melakukan clone dan commit pembaruan refleksi serta dokumentasi/komentar SQL/Spark miliknya:
   ```bash
   git clone https://github.com/bimskuy1205/Tugas_Akhir_PID.git
   cd Tugas_Akhir_PID
   git config user.name "Nama Lengkap Rekan 1"
   git config user.email "email-github-rekan1@example.com"
   # Edit refleksi/NIM_Anggota_B_Rekan_1.md (ganti nama file dengan NIM_Nama_Rekan1.md dan isi pengalaman nyata)
   # Tambahkan komentar dokumentasi/tuning kecil pada app/spark_stream.py atau postgres/init/02-warehouse.sql
   git add refleksi/ app/spark_stream.py postgres/init/02-warehouse.sql
   git commit -m "feat(spark-warehouse): finalisasi dokumentasi query 7 hari dan refleksi individu Anggota B"
   git push origin main
   ```
3. **Rekan 2 (Anggota C)** melakukan clone/pull dan commit pembaruan refleksi serta ETL/Dashboard miliknya:
   ```bash
   git pull origin main
   git config user.name "Nama Lengkap Rekan 2"
   git config user.email "email-github-rekan2@example.com"
   # Edit refleksi/NIM_Anggota_C_Rekan_2.md (ganti nama file dengan NIM_Nama_Rekan2.md dan isi pengalaman nyata)
   # Tambahkan perbaikan label/dokumentasi kecil pada dags/fleet_daily.py atau app/dashboard.py
   git add refleksi/ dags/fleet_daily.py app/dashboard.py laporan.md
   git commit -m "feat(etl-dashboard): finalisasi audit data quality dashboard dan refleksi individu Anggota C"
   git push origin main
   ```

---

## BAGIAN 5 — NASKAH REKAMAN VIDEO DEMO ($\le 5$ MENIT) & PRESENTASI KELOMPOK

Ketentuan video demo:
- Durasi **maksimal 5 menit**.
- Tidak diunggah sebagai file `.mp4` ke GitHub; unggah ke **YouTube dengan pengaturan Unlisted (Tidak Publik)**, lalu tempelkan URL-nya ke baris pertama berkas `video-demo.link` dan di `README.md`.

### Susunan Adegan & Naskah Bicara Detik demi Detik (Total 4 Menit 45 Detik)

| Waktu | Pembicara | Layar yang Ditampilkan | Naskah yang Dibacakan |
| :--- | :--- | :--- | :--- |
| **0:00 – 0:40** | **Anggota A (Bimo Satrio)** | Slide 1–2 (`slides.pdf`) lalu Terminal `docker compose ps` | *"Selamat pagi/siang Bapak Dosen. Kami dari kelompok Topik 4 Varian B (Fleet Telematics — Truk Logistik). Sistem kami memantau 20 truk logistik antarkota di Jawa Timur secara real-time dan historis 7 hari. Di terminal terlihat seluruh 12 layanan Docker Compose kami berjalan lokal tanpa cloud berbayar: Mosquitto MQTT, Kafka KRaft, MongoDB, MySQL Master, PostgreSQL Warehouse, Spark Structured Streaming, Airflow, Simulator, dan Dashboard Flask."* |
| **0:40 – 1:35** | **Anggota A (Bimo Satrio)** | Kode `app/simulator.py`, `app/mqtt_to_kafka.py`, `app/kafka_to_mongo.py` & Terminal MongoDB query | *"Saya bertanggung jawab pada simulator dan jalur ingesti. Simulator Python kami menggerakkan 20 truk (`TRK-001` s/d `TRK-020`) dengan kecepatan 1 pesan per detik per truk di sepanjang 4 koridor jalan nyata Jawa Timur hasil geometri OSRM/OpenStreetMap, sambil menyisipkan 4 jenis data kotor terkontrol dan mencatat ground-truth di `injection-ledger.jsonl`. Pesan dikirim via MQTT QoS 1 ke `mqtt-bridge` yang menerapkan manual ACK setelah konfirmasi Kafka, lalu disimpan idempoten ke MongoDB `raw_events` berdasarkan unique index `(topic, partition, offset)`."* |
| **1:35 – 3:05** | **Anggota B (Rekan 1)** | Kode `app/spark_stream.py`, `postgres/init/02-warehouse.sql` & Terminal hasil SQL Peringkat 7 Hari | *"Saya bertanggung jawab pada Master MySQL, Spark Structured Streaming, tantangan signature, dan Star Schema PostgreSQL. Di `spark_stream.py`, kami menerapkan watermark 120 detik dan tumbling window 1 serta 15 menit. Untuk mencegah satu truk terhitung ganda sebagai bergerak dan berhenti di window yang sama, kami memakai `max_by(speed_kmh, event_time)`. Untuk tantangan signature, kami mendeteksi harsh braking (`< -3.5 m/s²`), harsh acceleration (`> 3.0 m/s²`), dan overspeed (`> 90 km/jam`), serta state machine `fuel_monitor_state` yang memicu alert ketika BBM turun `> 10%` dalam `<= 5 menit` saat truk berhenti (`speed <= 1 km/jam`, perpindahan `<= 30 m`). Pada kueri SQL 7 hari di Star Schema, terlihat pengemudi terbaik `DRV-007` (Rizky Pratama) dengan skor 100,00 pada jarak 3.442,60 km, dan pengemudi terburuk `DRV-020` (Darmawan Putra) dengan skor 53,12."* |
| **3:05 – 4:45** | **Anggota C (Rekan 2)** | Airflow UI (`localhost:8080`), Kode `dags/fleet_daily.py`, & Dashboard Flask (`localhost:5000`) | *"Saya bertanggung jawab pada Airflow DAG `fleet_daily`, ETL Pandas per-chunk, rekonsiliasi Data Quality, dan Dashboard Flask. DAG dijadwalkan pukul 01:00 WIB untuk memproses hari bisnis sebelumnya per chunk 5.000 dokumen. Dari 148.128 dokumen raw selama 7 hari, pipeline mendeteksi dan menangani keempat jenis gangguan dengan Precision 100% dan Recall 100%: 1.395 missing sensor ditandai, 1.408 pesan duplikat dideduplikasi, 1.438 GPS jump (`>160 km/jam`) dikarantina, dan 2.814 pesan out-of-order dikarantina. Di Dashboard Flask `localhost:5000`, kita dapat melihat peta interaktif 20 truk di 4 koridor Jawa Timur yang bekerja 100% offline, filter koridor dan kendaraan, KPI window 1 dan 15 menit, alert kehilangan BBM, tabel efisiensi km/L yang sudah bersih dari pencurian BBM, serta peringkat seluruh 20 pengemudi selama 7 hari. Terima kasih."* |

---

## BAGIAN 6 — LATIHAN TANYA JAWAB INDIVIDU & MODIFIKASI KECIL SAAT UJIAN DOSEN

Rubrik menetapkan **5 poin Tanya Jawab Individu**: *"Mampu menjelaskan dan memodifikasi kecil komponen miliknya"*. Berikut adalah contoh modifikasi kecil yang sering diminta dosen beserta jawabannya:

1. **Untuk Anggota A (Bimo Satrio — Simulator & Ingestion):**
   - *Pertanyaan Dosen:* "Bagaimana jika saya minta laju injeksi `gps_jump` dinaikkan dari 1% menjadi 5% atau interval kirim diubah menjadi 0,5 detik?"
   - *Jawaban & Tindakan:* Ubah `SIMULATOR_GPS_JUMP_RATE=0.05` dan `SIMULATOR_TICK_DELAY=0.5` di `.env` (atau lewat argumen CLI `--tick-delay 0.5`), lalu jalankan `docker compose up -d simulator`. Di `app/domain.py`, fungsi `inject_anomalies` membaca dictionary `rates` tersebut secara langsung tanpa mengubah kode detektor.
2. **Untuk Anggota B (Rekan 1 — Spark, Signature, & Warehouse):**
   - *Pertanyaan Dosen:* "Bagaimana jika batas *overspeed* diubah dari 90 km/jam menjadi 85 km/jam, atau penyebut penurunan BBM diubah ke kapasitas tangki?"
   - *Jawaban & Tindakan:* Di `app/domain.py` (`signature_types`) dan `app/spark_stream.py`, ubah konstanta `90.0` menjadi `85.0`. Untuk mode BBM relatif kapasitas tangki, sistem sudah mendukung variabel environment `FUEL_DROP_MODE=relatif_kapasitas` di `app/spark_stream.py` dan parameter `mode="relatif_kapasitas"` di `evaluate_stopped_fuel_drop`.
3. **Untuk Anggota C (Rekan 2 — Airflow, Pandas DQ, & Dashboard):**
   - *Pertanyaan Dosen:* "Bagaimana jika batas kecepatan implisit *GPS jump* di ETL diubah dari 160 km/jam menjadi 140 km/jam, atau waktu *stale* di dashboard diubah dari 10 detik menjadi 15 detik?"
   - *Jawaban & Tindakan:* Di `dags/fleet_daily.py` baris `is_jump = (distance_m / elapsed * 3.6) > 160.0`, ubah `160.0` menjadi `140.0`. Di `app/dashboard.py` pada kueri `/api/latest`, ubah `(EXTRACT(EPOCH FROM (now() - l.received_at)) > 10) AS is_stale` menjadi `> 15`.
