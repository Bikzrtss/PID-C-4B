# Naskah Lengkap & Panduan Teknis Video Demo 5 Menit (VS Code + Docker + Browser)
**Proyek Akhir Pengolahan dan Integrasi Data (PID) — Topik 4 Varian B: Fleet Telematics (Truk Logistik)**
- **Kelas:** PID-C · **Dosen Pengampu:** Achmad Basuki, S.T., M.MG., Ph.D. (FILKOM Universitas Brawijaya)
- **Tim:** Bimo Satrio (`@bimskuy1205`), Shelly Pasaribu (`@shellyayanoya`), Vico Andhika Pratama (`@vychoophy`)
- **Target Durasi:** **Tepat 4 menit 45 detik – 5 menit 00 detik** (sesuai ketentuan rubrik maksimal 5 menit)
- **Repositori:** https://github.com/bimskuy1205/Tugas_Akhir_PID (Commit terverifikasi: `30730e4`)

---

## A. Jawaban: Apakah Video Direkam Langsung di VS Code?

**YA, sangat disarankan direkam langsung di VS Code + Google Chrome** (menggunakan OBS Studio / Loom / Windows Game Bar `Win + Alt + R`, resolusi **1920×1080 Full HD**, mikrofon jernih).

Mengapa kombinasi **VS Code + Chrome** menjadi standar terbaik untuk rubrik dosen?
1. **Bukti Reprodusibilitas Lokal (5 poin):** Dosen melihat langsung seluruh 14 kontainer berjalan di laptop Anda lewat terminal VS Code — bukan sekadar slide statis.
2. **Bukti Penguasaan Kode (15 poin kontribusi individu):** Anda dapat menunjuk langsung file kode (`docker-compose.yml`, `app/spark_stream.py`, `dags/fleet_daily.py`, `app/backfill.py`) sambil menjalankan perintah verifikasinya di terminal bawah VS Code.
3. **Bukti Pipeline End-to-End Real-Time + Batch (35 poin):** Berpindah cepat dari terminal VS Code ke Dashboard lokal (`http://localhost:5000`), Apache Airflow UI (`http://localhost:8080`), dan GitHub Issues (`F01–F09`) membuktikan seluruh 10 materi kuliah terintegrasi nyata.

---

## B. Persiapan Wajib 3 Menit SEBELUM Menekan Tombol Rekam

1. **Pastikan seluruh 14 layanan sudah menyala sehat lebih dulu** agar durasi 5 menit tidak habis menunggu build/backfill:
   ```bash
   cd "/workspaces/ai-driven-coding/Tugas Akhir_PID"
   bash scripts/run_demo_vscode.sh
   ```
   Pastikan muncul `[SELESAI - 0 ERROR]` sebelum mulai merekam. Lalu bersihkan layar terminal dengan `clear`.
2. **Buka 4 tab di Google Chrome terlebih dahulu:**
   - Tab 1: `http://localhost:5000` (Dashboard Lokal Fleet Command Center)
   - Tab 2: `http://localhost:8080` (Apache Airflow Webserver — sudah login `admin` / `change-me-airflow-locally`, buka DAG `fleet_daily`)
   - Tab 3: `https://github.com/bimskuy1205/Tugas_Akhir_PID/issues` (9 Tiket Finalisasi `#1`–`#9` `F01–F09`)
   - Tab 4: `https://tugas-akhir-pid.vercel.app` (Live Preview Publik Vercel — ditunjukkan singkat 10 detik di akhir sebagai nilai bonus)
3. **Atur tampilan VS Code:**
   - Buka 3 file di tab editor VS Code agar tinggal klik saat menjelaskan: `docker-compose.yml`, `app/spark_stream.py`, `dags/fleet_daily.py`.
   - Perbesar font terminal (`Ctrl + =` 1–2 kali) supaya teks di video terbaca tajam.
   - Matikan notifikasi desktop / WhatsApp (aktifkan *Do Not Disturb* Windows).

---

## C. Skenario Lengkap Detik-per-Detik (Durasi Total: 05:00)

---

### SEGMEN 1 — Pembukaan, Konteks Topik 4B, & Arsitektur 14 Layanan (`00:00 – 00:40`)
- **Tampilan Layar:** VS Code menampilkan `docker-compose.yml` di atas + Terminal Bash di bawah (atau Slide 1–3 singkat selama 10 detik lalu langsung masuk VS Code).
- **Perintah yang Dieksekusi di Terminal VS Code:**
  ```bash
  docker compose ps -a
  ```
- **Fungsi Perintah & Mengapa Perintah Ini Penting:**
  - `docker compose ps -a` menampilkan **seluruh 14 layanan** secara jujur: **12 layanan persisten** (`mqtt`, `kafka`, `mongo`, `mysql`, `postgres`, `mqtt-bridge`, `raw-writer`, `simulator`, `spark`, `airflow-scheduler`, `airflow-webserver`, `dashboard`) berstatus `Up (healthy)`, dan **2 layanan one-shot** (`backfill` & `airflow-init`) berstatus `Exited (0)`.
  - Flag `-a` (*all*) penting agar kontainer *one-shot* yang sudah selesai (`Exited (0)`) ikut terlihat — membuktikan backfill 7 hari dan migrasi database Airflow telah tuntas tanpa error.
  - **Mengapa arsitektur di `docker-compose.yml` memakai startup bertahap + MySQL TCP healthcheck?**
    Pada VM lokal dengan RAM terbatas (2,8 GiB), `mysql:8.0` menjalankan *temporary init server* di Unix socket sebelum membuka port TCP `3306`. Dengan healthcheck `--protocol=TCP -h 127.0.0.1` dan `depends_on: backfill: condition: service_completed_successfully`, sistem menjamin database benar-benar siap menerima koneksi TCP serta mencegah lonjakan RAM saat startup paralel.
- **Naskah Narasi (Baca Natural ~35 detik):**
  > "Assalamualaikum warahmatullahi wabarakatuh, selamat pagi Pak Achmad Basuki. Kami dari Kelompok Topik 4 Varian B — Fleet Telematics Truk Logistik, beranggotakan saya Bimo Satrio, bersama Shelly Pasaribu dan Vico Andhika Pratama dari kelas PID-C. Pada proyek akhir ini kami membangun pipeline data siber-fisik end-to-end 100% lokal di Docker Compose untuk memantau 20 truk logistik antarkota di empat koridor jalan nyata Jawa Timur. Di terminal VS Code ini kita lihat perintah `docker compose ps -a`: seluruh 14 layanan aktif — 12 layanan persisten menyala sehat mulai dari Mosquitto MQTT, Kafka KRaft, MongoDB, MySQL, PostgreSQL, Spark, Airflow, hingga Flask Dashboard, serta 2 layanan one-shot `backfill` dan `airflow-init` telah selesai dengan status `Exited (0)`."

---

### SEGMEN 2 — Jalur Ingestion Real-Time (Simulator → MQTT → Bridge → Kafka → MongoDB) (`00:40 – 01:30`)
- **Tampilan Layar:** Terminal VS Code (tetap terbuka).
- **Perintah yang Dieksekusi di Terminal VS Code:**
  ```bash
  docker compose logs --tail=6 simulator mqtt-bridge raw-writer
  docker compose exec -T mongo mongosh \
    "mongodb://fleet_app:change-me-mongo-locally@127.0.0.1:27017/fleet?authSource=admin&serverSelectionTimeoutMS=30000" \
    --quiet --eval \
    "printjson({raw_events: db.raw_events.estimatedDocumentCount(), raw_invalid: db.raw_invalid.estimatedDocumentCount(), sample: db.raw_events.findOne({}, {_id:0, 'payload.vehicle_id':1, 'payload.timestamp':1, 'payload.data.speed_kmh':1, 'payload.data.fuel_l':1})})"
  ```
- **Fungsi Perintah & Mengapa Kode Ini Dirancang Demikian:**
  - `docker compose logs --tail=6 simulator mqtt-bridge raw-writer`: membuktikan aliran data langsung (*live ingestion*) 20 truk pada frekuensi **1 Hz** (20 pesan/detik).
  - Di dalam `app/mqtt_to_kafka.py`, kami menerapkan **Manual ACK MQTT QoS 1**: pesan dari Mosquitto hanya di-acknowledge *setelah* `KafkaProducer.send(...).get()` mengonfirmasi penyimpanan di topik `telematics.raw` (key=`device_id` agar urutan per truk terjaga dalam partisi). Ini menjamin semantik *at-least-once*.
  - Di dalam `app/kafka_to_mongo.py` (*raw-writer*), setiap dokumen disimpan ke koleksi `raw_events` dengan unique index `(source.topic, source.partition, source.offset)` dan *manual offset commit* — artinya data mentah beserta duplikatnya tetap diarsipkan utuh untuk audit Data Quality, sedangkan JSON rusak dikarantina ke `raw_invalid`.
  - Di dalam `app/backfill.py`, pengisian historis 7 hari memakai **`insert_many(..., ordered=False)`** (bukan `UpdateOne` satu-per-satu) sehingga penulisan 148 ribu dokumen ke MongoDB berlangsung 50× lebih cepat dan tetap idempoten dengan mengabaikan *duplicate key* kode `11000`.
  - Pada perintah `mongosh`, kami menggunakan `estimatedDocumentCount()` dan `serverSelectionTimeoutMS=30000` agar pembacaan jumlah dokumen (`159.538+` dokumen) berjalan instan (<1 detik) tanpa *full collection scan*.
- **Naskah Narasi (~45 detik):**
  > "Sekarang kita lihat jalur ingestion real-time. Simulator Python membangkitkan telemetri GPS berbasis jalur jalan nyata OSRM, kecepatan, akselerasi, suhu mesin, dan level BBM untuk 20 truk setiap detik, sekaligus menyisipkan 4 jenis gangguan data kotor secara terkontrol. Pesan dikirim ke MQTT QoS 1, diteruskan oleh `mqtt-bridge` ke Apache Kafka dengan manual ACK hanya setelah broker mengonfirmasi penerimaan, lalu diarsipkan utuh ke MongoDB oleh `raw-writer`. Dari query `mongosh` terlihat koleksi `raw_events` menyimpan lebih dari 159 ribu dokumen mentah — gabungan backfill 7 hari dan aliran live — dengan `raw_invalid` bernilai nol."

---

### SEGMEN 3 — Stream Processing Apache Spark & Tantangan Signature (`01:30 – 02:20`)
- **Tampilan Layar:** Klik singkat tab editor `app/spark_stream.py` di VS Code (5 detik), lalu jalankan query PostgreSQL di terminal VS Code.
- **Perintah yang Dieksekusi di Terminal VS Code:**
  ```bash
  docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c \
    "SELECT window_minutes, COUNT(*) AS rows, ROUND(AVG(avg_speed_kmh)::numeric, 2) AS avg_kmh FROM realtime_windows GROUP BY window_minutes ORDER BY window_minutes;"
  docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c \
    "SELECT signature_type, COUNT(*) AS total FROM realtime_signatures GROUP BY signature_type ORDER BY total DESC;"
  docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c \
    "SELECT vehicle_id, detected_at, ROUND(drop_pct::numeric, 2) AS drop_pct, rule FROM realtime_fuel_alerts ORDER BY detected_at DESC LIMIT 5;"
  ```
- **Fungsi Perintah & Mengapa Kode Spark Dirancang Demikian:**
  - `realtime_windows`: hasil agregasi **Spark Structured Streaming** dari Kafka dengan **watermark 120 detik** dan dua **tumbling window** (**1 menit** dan **15 menit**), di-upsert idempoten ke PostgreSQL (`ON CONFLICT DO UPDATE`).
  - `realtime_signatures`: deteksi perilaku agresif real-time berdasarkan ambang batas ketat dari spesifikasi (`harsh_braking`: akselerasi `< -3,5 m/s²`, `harsh_acceleration`: `> +3,0 m/s²`, `overspeed`: kecepatan `> 90,0 km/jam`).
  - `realtime_fuel_alerts`: deteksi **stateful** kehilangan BBM saat berhenti — Spark menyimpan state `fuel_monitor_state` per truk; bila truk berhenti (`speed < 2 km/jam` dan pergeseran Haversine `<= 20 m`) lalu BBM turun **`> 10%` relatif terhadap BBM awal berhenti dalam `<= 5 menit`**, sistem memicu alert otomatis (`TRK-001`, `TRK-006`, `TRK-014` sebesar `12,04%–12,06%`).
- **Naskah Narasi (~50 detik):**
  > "Di jalur pemrosesan aliran, `app/spark_stream.py` mengonsumsi topik Kafka `telematics.raw` dengan watermark 120 detik untuk menangani keterlambatan pesan. Spark menghasilkan tiga keluaran paralel ke PostgreSQL: pertama, tabel `realtime_windows` berisi agregat tumbling window 1 menit dan 15 menit; kedua, `realtime_signatures` yang menangkap peristiwa harsh braking, harsh acceleration, dan overspeed secara langsung; dan ketiga, `realtime_fuel_alerts` — tantangan signature utama kami — yang melacak state tiap truk saat berhenti dan langsung memicu peringatan ketika BBM turun lebih dari 10 persen dalam 5 menit, terlihat terdeteksi pada TRK-001, TRK-006, dan TRK-014."

---

### SEGMEN 4 — Master Data MySQL, Airflow ETL Pandas, Data Quality 100%, & Star Schema 7 Hari (`02:20 – 03:20`)
- **Tampilan Layar:** Terminal VS Code → lalu pindah ke Chrome Tab 2 (`http://localhost:8080` Airflow UI, 10 detik).
- **Perintah yang Dieksekusi di Terminal VS Code:**
  ```bash
  docker compose exec -T -e MYSQL_PWD=change-me-locally mysql mysql -ufleet_app fleet -e \
    "SELECT (SELECT COUNT(*) FROM vehicles) AS vehicles, (SELECT COUNT(*) FROM drivers) AS drivers, (SELECT COUNT(*) FROM routes) AS routes, (SELECT COUNT(*) FROM thresholds) AS thresholds;"
  docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c \
    "SELECT COUNT(DISTINCT date_key) AS days, COUNT(*) AS driver_daily_rows FROM fact_driver_daily;"
  curl -fsS http://localhost:5000/api/summary
  ```
- **Fungsi Perintah & Mengapa Kode Batch ETL Dirancang Demikian:**
  - `mysql` query (memakai `-e MYSQL_PWD=...` agar aman tanpa warning CLI): memverifikasi 5 tabel master (`20` truk, `20` sopir, `4` koridor rute, `20` penugasan sopir, `8` ambang batas aturan).
  - Di dalam `dags/fleet_daily.py` (DAG Apache Airflow terjadwal harian pukul `01:00 WIB`, `catchup=True`), ETL membaca MongoDB **per chunk 5.000 dokumen** agar hemat memori, melakukan join dengan MySQL master (dilengkapi retry PyMySQL), lalu menerapkan **4 aturan Data Quality independen tanpa membaca ground-truth ledger**:
    1. `duplicate` (deduplikasi berdasarkan `event_id` pertama),
    2. `missing` (flag sensor hilang agar tidak merusak agregasi sensor terkait),
    3. `out_of_order` (karantina jika `timestamp` mundur dibanding urutan offset sebelumnya),
    4. `gps_jump` (karantina jika kecepatan implisit Haversine `> 160 km/jam` — dipisahkan dari `out_of_order` agar **0 false positive**!).
  - Hasil bersih dimuat secara idempoten ke **Star Schema PostgreSQL** (`5` dimensi + `5` fakta + `3` tabel audit DQ). Pada `app/dashboard.py`, query audit DQ memakai `DISTINCT ON (interval_start) ORDER BY completed_at DESC` sehingga re-run Airflow tidak pernah menyebabkan hitung ganda.
  - `curl -fsS http://localhost:5000/api/summary` membuktikan angka terverifikasi langsung dari warehouse 7 hari: `142.499` event valid, `63.194,09 km`, `18.567,39 L`, efisiensi `3,40 km/L`, `21` alert BBM diam, dan **Precision 100% / Recall 100%** pada seluruh 4 aturan DQ (`7.055` gangguan tertangkap, `0 FP`, `0 FN`).
- **Naskah Narasi (~60 detik):**
  > "Untuk jalur batch, MySQL menyimpan data master 20 truk, 20 pengemudi, 4 rute, dan 8 threshold aturan. Di Apache Airflow — yang dapat dilihat aktif di `localhost:8080` — DAG `fleet_daily` mengekstrak arsip MongoDB per chunk 5.000 dokumen dengan Pandas, lalu membersihkan 4 jenis data kotor secara independen tanpa mengintip ledger ground truth. Dari endpoint `/api/summary`, warehouse Star Schema 7 hari memuat 140 baris skor pengemudi harian dan 142.499 fakta valid dengan total jarak 63.194 kilometer, efisiensi rata-rata 3,40 kilometer per liter, 21 episode alert kehilangan BBM saat diam, serta rekonsiliasi Data Quality tepat 100 persen Precision dan 100 persen Recall — nol false positive dan nol false negative."

---

### SEGMEN 5 — Pengujian Otomatis 22/22 Unit & Contract Tests (`03:20 – 03:50`)
- **Tampilan Layar:** Terminal VS Code.
- **Perintah yang Dieksekusi di Terminal VS Code:**
  ```bash
  docker compose exec -T dashboard python -m unittest discover -s tests -v
  ```
- **Fungsi Perintah & Mengapa Pengujian Ini Penting:**
  - Menjalankan langsung **22 pengujian otomatis** (`10` test domain di `tests/test_domain.py` + `12` test ETL/DQ/API/kontrak infrastruktur di `tests/test_etl_and_api.py`) di dalam kontainer `dashboard`.
  - Menguji batas ketat *harsh braking/accel/overspeed*, rumus skor `0–100` dengan ambang minimum jarak `10 km`, isolasi *out-of-order* agar tidak menjadi *false positive* `gps_jump`, mode deteksi BBM diam (`>10%`, `<=5 menit`, `<=20 m`), 14 layanan Compose, 13 endpoint API Flask, serta integritas snapshot JSON — semuanya lulus dalam `< 0,1 detik` (**0 gagal, 0 error, 0 skip**).
- **Naskah Narasi (~30 detik):**
  > "Untuk memastikan keandalan logika bisnis dan reprodusibilitas, kami juga melengkapi sistem dengan 22 pengujian otomatis — 10 unit test domain dan 12 test kontrak ETL, Data Quality, API, serta Docker Compose. Saat dieksekusi langsung di dalam container `dashboard`, seluruh 22 test lulus dalam di bawah 0,1 detik tanpa satu pun kegagalan maupun test yang dilewati."

---

### SEGMEN 6 — Demo Live Dashboard Lokal (`http://localhost:5000`) & 3 Temuan Analitik (`03:50 – 04:40`)
- **Tampilan Layar:** Chrome Tab 1 (`http://localhost:5000` — geser pelan dari atas ke bawah, coba filter 1 rute, tunjukkan tabel peringkat pengemudi & matriks DQ).
- **Yang Ditunjukkan di Layar:**
  1. **KPI Bar Atas:** `20 / 20 Truk Live (Fresh <= 10s)`, `142.499 Sampel Valid`, `3,40 km/L`, `21 Alert BBM`, `DQ 100% / 100%`.
  2. **Peta SVG 4 Koridor Jawa Timur (100% Offline Tanpa API Cloud):** 20 titik truk bergerak real-time sepanjang koridor SBY–Malang, SBY–Probolinggo, SBY–Jombang, dan SBY–Tuban.
  3. **Panel Audit DQ & Feed Alert BBM Real-Time:** membuktikan transparansi kualitas data dan notifikasi kehilangan BBM `> 10%`.
  4. **Tabel Peringkat 20 Pengemudi 7 Hari (3 Temuan Berbasis Data):**
     - **Temuan 1 (Disparitas Perilaku):** Pengemudi teladan `DRV-007` & `DRV-003` meraih skor **100,00** (0 penalti), sedangkan `DRV-020` (Darmawan Putra) hanya **53,12** (`1.337` poin penalti).
     - **Temuan 2 (Korelasi Agresivitas vs Boros BBM):** Pengemudi disiplin (`DRV-003`) mencapai **4,68 km/L**, sedangkan pengemudi agresif (`DRV-020`) hanya **2,43 km/L** — pemborosan hingga **48,1%**.
     - **Temuan 3 (Isolasi Kebocoran/Pencurian BBM):** Sebanyak **21 episode penurunan BBM > 10% saat berhenti** berhasil diisolasi ke `fact_fuel_alerts` sehingga tidak mendistorsi perhitungan efisiensi `km/L` armada.
- **Naskah Narasi (~50 detik):**
  > "Seluruh data real-time dan historis disajikan pada Dashboard Command Center lokal di `localhost:5000` tanpa API peta berbayar. Di bagian atas terlihat 20 truk bergerak live di empat koridor Jawa Timur dengan status Fresh di bawah 10 detik. Dari analitik 7 hari kami merangkum tiga temuan nyata: pertama, kesenjangan perilaku pengemudi sangat tajam dari skor 100 milik DRV-007 hingga 53,12 milik DRV-020; kedua, gaya mengemudi agresif berkorelasi langsung dengan pemborosan BBM hingga 48 persen antara 4,68 dan 2,43 kilometer per liter; dan ketiga, isolasi 21 episode penurunan BBM saat berhenti menjaga akurasi metrik efisiensi armada tetap objektif di 3,40 kilometer per liter."

---

### SEGMEN 7 — Kolaborasi GitHub Issues (`F01–F09`), Live Preview Vercel, & Penutup (`04:40 – 05:00`)
- **Tampilan Layar:** Klik cepat Chrome Tab 3 (`https://github.com/bimskuy1205/Tugas_Akhir_PID/issues` — tunjukkan 9 tiket `F01–F09` dengan assignee 3 anggota) dan Tab 4 (`https://tugas-akhir-pid.vercel.app` — 5 detik).
- **Naskah Narasi (~20 detik):**
  > "Seluruh pengerjaan tim terdokumentasi di GitHub `bimskuy1205/Tugas_Akhir_PID` dengan 9 tiket terukur (`F01–F09`) yang terbagi merata 30 poin per anggota, dilengkapi juga live preview publik di `tugas-akhir-pid.vercel.app`. Demikian demo end-to-end proyek akhir PID Topik 4 Varian B dari kelompok kami. Terima kasih, wassalamualaikum warahmatullahi wabarakatuh."

---

## D. Cheat-Sheet Jawaban Cepat untuk Sesi Tanya Jawab Dosen

| Pertanyaan Favorit Dosen | Jawaban Teknis Singkat & Tepat Sasaran |
| --- | --- |
| *"Kenapa pakai MongoDB DAN PostgreSQL sekaligus?"* | **MongoDB** menyimpan dokumen JSON mentah apa adanya (*schema-on-read* + duplikat offset berbeda + karantina `raw_invalid`) sebagai *source of truth* audit. **PostgreSQL** menyimpan model relasional terstruktur **Star Schema** (*schema-on-write*) agar query analitik OLAP 7 hari, join dimensi, dan agregasi dashboard berjalan cepat dan terindeks. |
| *"Bagaimana menjamin deteksi 4 data kotor tidak 'curang' baca ledger?"* | `dags/fleet_daily.py` menerapkan 4 aturan heuristik murni pada data sensor (`event_id` duplikat, field null/hilang, `timestamp` mundur terhadap offset Kafka, dan kecepatan Haversine `> 160 km/jam`). File `injection-ledger.jsonl` **hanya** dipakai *setelah* deteksi selesai untuk menghitung metrik evaluasi Precision & Recall. |
| *"Apa yang terjadi jika Airflow dijalankan ulang untuk hari yang sama?"* | Pipeline **100% idempoten**: pemuatan dimensi dan fakta memakai `ON CONFLICT (...) DO UPDATE`, dan query dashboard memakai `DISTINCT ON (interval_start) ORDER BY completed_at DESC` pada `dq_runs` sehingga angka tidak pernah berlipat ganda. |
| *"Kenapa `backfill.py` diganti dari `UpdateOne` ke `insert_many`?"* | Pada VM Docker RAM 2,8 GiB, 148 ribu `UpdateOne` memicu *index scan + query planning* berulang hingga 162 detik/batch dan menyebabkan timeout PyMongo (`_OperationCancelled`). Dengan `insert_many(..., ordered=False)` dan mengabaikan kode duplikat `11000`, penulisan 50× lebih cepat dan tetap idempoten. |
| *"Bagaimana kalau saya ubah threshold `harsh_braking` dari `-3.5` jadi `-3.0`?"* | Ambang batas tersimpan di tabel `thresholds` MySQL (`mysql/init/01-master.sql`) dan konstanta `app/domain.py`; cukup ubah nilai tersebut, restart/trigger ulang `fleet_daily`, maka skor `fact_driver_daily` otomatis terhitung ulang secara deterministik. |
