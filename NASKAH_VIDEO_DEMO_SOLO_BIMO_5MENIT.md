# Naskah Lengkap Video Demo 5 Menit — 1 Pembicara (Solo: Bimo Satrio)
**Proyek Akhir Pengolahan dan Integrasi Data (PID) — Topik 4 Varian B: Fleet Telematics (Truk Logistik)**
- **Pembicara:** Bimo Satrio (mewakili Kelompok Topik 4B: Bimo Satrio, Shelly Pasaribu, Vico Andhika Pratama · Kelas PID-C · FILKOM UB)
- **Target Durasi:** **04:50 – 05:00** (ritme bicara santai, jelas, dan mengalir ±150 kata/menit)
- **Format Rekaman:** Screen-record **VS Code + Google Chrome** (1920×1080 Full HD, OBS / Windows Game Bar `Win+Alt+R` / Loom)

---

## Persiapan 2 Menit Sebelum Tekan Record
1. Pastikan 14 layanan Docker sudah menyala sehat (`bash scripts/run_demo_vscode.sh` → `[SELESAI - 0 ERROR]`), lalu ketik `clear` di Terminal VS Code agar layar bersih.
2. Siapkan 3 file terbuka di tab editor VS Code: `docker-compose.yml`, `app/spark_stream.py`, `dags/fleet_daily.py`.
3. Siapkan 4 tab Chrome:
   - Tab 1: `http://localhost:5000` (Dashboard Lokal Fleet Command Center)
   - Tab 2: `http://localhost:8080` (Apache Airflow Webserver — login `admin` / `change-me-airflow-locally`, buka DAG `fleet_daily`)
   - Tab 3: `https://github.com/bimskuy1205/Tugas_Akhir_PID/issues` (9 Tiket Finalisasi `F01–F09`)
   - Tab 4: `https://tugas-akhir-pid.vercel.app` (Live Preview Publik Vercel)

---

## Naskah Full Mengalir Step-by-Step (`00:00 – 05:00`)

### [00:00 – 00:45] Pembukaan, Arsitektur 14 Layanan, & Status Docker Compose
**[LAYAR: Buka VS Code — panel atas tampilkan `docker-compose.yml`, panel bawah Terminal Bash kosong.]**

> "Assalamualaikum warahmatullahi wabarakatuh, selamat pagi Pak Achmad Basuki. Saya Bimo Satrio, mewakili kelompok kami dari kelas PID-C bersama Shelly Pasaribu dan Vico Andhika Pratama. Pada proyek akhir ini kami mengerjakan **Topik 4 Varian B, yaitu Fleet Telematics untuk Armada Truk Logistik**, yang menggabungkan seluruh sepuluh materi perkuliahan PID menjadi satu pipeline data siber-fisik *end-to-end* yang berjalan 100% lokal di Docker Compose tanpa layanan cloud berbayar.
>
> Untuk membuktikan seluruh arsitektur berjalan nyata, saya mulai langsung dari terminal VS Code dengan mengecek status seluruh kontainer."

**[KETIK & ENTER DI TERMINAL VS CODE:]**
```bash
docker compose ps -a
```
> "Di sini saya memakai flag `-a` supaya seluruh **14 layanan** terlihat transparan: ada **12 layanan persisten** yang seluruhnya menyala sehat — mulai dari Mosquitto MQTT, Apache Kafka KRaft, MongoDB, MySQL, PostgreSQL, MQTT Bridge, Raw Writer, Simulator, Apache Spark, Airflow Scheduler & Webserver, hingga Dashboard Flask — ditambah **2 job inisialisasi one-shot**, yaitu `backfill` dan `airflow-init`, yang keduanya tuntas dengan status `Exited (0)`.
>
> Di `docker-compose.yml` ini kami juga menyusun startup secara bertahap dan mengubah healthcheck MySQL 8 memakai `--protocol=TCP` ke `127.0.0.1`, bukan Unix socket `localhost`, supaya saat dijalankan bersih lewat `docker compose down -v` di laptop dosen atau mesin RAM terbatas 2,8 GiB, tidak ada *race condition* koneksi maupun lonjakan memori."

---

### [00:45 – 01:35] Jalur Real-Time Ingestion (Simulator 1 Hz → MQTT → Kafka → MongoDB)
**[LAYAR: Tetap di Terminal VS Code.]**

> "Sekarang kita lihat bagaimana aliran data *real-time* bergerak dari hulu. Simulator Python kami menggerakkan **20 truk logistik** di sepanjang empat koridor jalan nyata Jawa Timur berbasis OSRM — Surabaya menuju Malang, Probolinggo, Jombang, dan Tuban — dengan laju **1 pesan per detik per truk**, atau 20 pesan per detik, sekaligus menyisipkan empat jenis data kotor secara terkontrol. Mari kita cek log live dan arsip mentahnya di MongoDB."

**[KETIK & ENTER DI TERMINAL VS CODE:]**
```bash
docker compose logs --tail=6 simulator mqtt-bridge raw-writer
docker compose exec -T mongo mongosh \
  "mongodb://fleet_app:change-me-mongo-locally@127.0.0.1:27017/fleet?authSource=admin&serverSelectionTimeoutMS=30000" \
  --quiet --eval \
  "printjson({raw_events: db.raw_events.estimatedDocumentCount(), raw_invalid: db.raw_invalid.estimatedDocumentCount(), sample: db.raw_events.findOne({}, {_id:0, 'payload.vehicle_id':1, 'payload.timestamp':1, 'payload.data.speed_kmh':1, 'payload.data.fuel_l':1})})"
```
> "Mengapa arsitekturnya kami buat berlapis seperti ini? Pertama, di `mqtt-bridge`, kami menerapkan **manual ACK MQTT QoS 1** — pesan baru di-acknowledge ke Mosquitto *setelah* Kafka mengonfirmasi penyimpanan di topik `telematics.raw` dengan key `device_id`, sehingga tidak ada pesan hilang (*at-least-once*) dan urutan tiap truk terjaga. Kedua, `raw-writer` mengarsipkan seluruh dokumen mentah — termasuk duplikatnya — ke MongoDB dengan indeks unik `(topic, partition, offset)` untuk kebutuhan audit Data Quality, sedangkan JSON rusak dipisah ke `raw_invalid`.
>
> Dari hasil query `mongosh` terlihat `raw_events` sudah menampung lebih dari **159 ribu dokumen** gabungan backfill 7 hari dan live stream, dengan `raw_invalid` bernilai nol. Di `app/backfill.py`, penulisan historis 7 hari kami optimalkan memakai `insert_many(ordered=False)` dengan mengabaikan kode duplikat `11000`, sehingga 50 kali lebih cepat dari upsert satu-per-satu dan tetap idempoten."

---

### [01:35 – 02:25] Stream Processing Apache Spark & Tantangan Signature Real-Time
**[LAYAR: Klik sebentar tab `app/spark_stream.py` di editor atas VS Code (3 detik), lalu jalankan 3 query di Terminal VS Code.]**

> "Dari Kafka, aliran data yang sama langsung dikonsumsi secara paralel oleh **Apache Spark Structured Streaming** pada `app/spark_stream.py` dengan **watermark 120 detik** untuk mentoleransi data terlambat. Mari kita cek langsung tiga hasil keluaran Spark di PostgreSQL."

**[KETIK & ENTER DI TERMINAL VS CODE:]**
```bash
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c \
  "SELECT window_minutes, COUNT(*) AS rows, ROUND(AVG(avg_speed_kmh)::numeric, 2) AS avg_kmh FROM realtime_windows GROUP BY window_minutes ORDER BY window_minutes;"
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c \
  "SELECT signature_type, COUNT(*) AS total FROM realtime_signatures GROUP BY signature_type ORDER BY total DESC;"
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c \
  "SELECT vehicle_id, detected_at, ROUND(drop_pct::numeric, 2) AS drop_pct, rule FROM realtime_fuel_alerts ORDER BY detected_at DESC LIMIT 5;"
```
> "Hasilnya langsung terlihat nyata: tabel pertama, `realtime_windows`, menyimpan agregat **tumbling window 1 menit dan 15 menit** untuk rata-rata kecepatan armada. Tabel kedua, `realtime_signatures`, menangkap secara instan peristiwa mengemudi agresif dengan ambang ketat — *harsh braking* di bawah `-3,5 m/s²`, *harsh acceleration* di atas `+3,0 m/s²`, dan *overspeed* di atas `90 km/jam`.
>
> Dan yang paling krusial pada tabel ketiga adalah tantangan signature utama Topik 4B, yaitu `realtime_fuel_alerts`. Spark memelihara *state* per kendaraan: begitu truk berhenti dengan kecepatan di bawah 2 km/jam dan pergeseran GPS maksimal 20 meter, namun bahan bakarnya turun **lebih dari 10 persen dalam 5 menit**, Spark langsung menembakkan alert kebocoran atau dugaan pencurian BBM — di sini terdeteksi jelas pada `TRK-001`, `TRK-006`, dan `TRK-014` sebesar `12,04` hingga `12,06` persen."

---

### [02:25 – 03:20] Master Data MySQL, Airflow ETL Pandas, Data Quality 100%, & Star Schema 7 Hari
**[LAYAR: Jalankan perintah di Terminal VS Code, lalu pindah sebentar ke Chrome Tab 2 (`http://localhost:8080` Airflow UI) saat menyebut Airflow.]**

> "Beralih ke jalur *batch*, MySQL 8 berperan sebagai basis data master referensi untuk 20 truk, 20 pengemudi, 4 rute OSRM, penugasan sopir, dan 8 threshold aturan. Sementara itu, Apache Airflow — yang dapat kita lihat berjalan sehat di `localhost:8080` — menjadwalkan DAG `fleet_daily` setiap pukul 01.00 WIB. Mari kita verifikasi tabel master MySQL, isi Star Schema 7 hari, serta ringkasan Data Quality melalui API."

**[KETIK & ENTER DI TERMINAL VS CODE:]**
```bash
docker compose exec -T -e MYSQL_PWD=change-me-locally mysql mysql -ufleet_app fleet -e \
  "SELECT (SELECT COUNT(*) FROM vehicles) AS vehicles, (SELECT COUNT(*) FROM drivers) AS drivers, (SELECT COUNT(*) FROM routes) AS routes, (SELECT COUNT(*) FROM thresholds) AS thresholds;"
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c \
  "SELECT COUNT(DISTINCT date_key) AS days, COUNT(*) AS driver_daily_rows FROM fact_driver_daily;"
curl -fsS http://localhost:5000/api/summary
```
> "Di dalam `dags/fleet_daily.py`, Pandas mengekstrak arsip MongoDB per *chunk* 5.000 dokumen agar hemat memori, melakukan *join* ke MySQL, lalu membersihkan **empat jenis data kotor secara independen tanpa pernah mengintip file ledger** — yaitu `duplicate`, `missing`, `out_of_order`, dan `gps_jump` di atas `160 km/jam`. File ledger hanya dipakai di tahap akhir untuk mengaudit akurasinya.
>
> Hasilnya terlihat pada output `/api/summary`: Star Schema PostgreSQL telah memuat lengkap **7 hari** dan **140 baris skor pengemudi harian** (`142.499` event valid, `63.194 km`, rata-rata efisiensi `3,40 km/L`, `21` alert BBM diam), dengan rekonsiliasi Data Quality tepat **100 persen Precision dan 100 persen Recall — nol false positive dan nol false negative** di keempat aturan. Seluruh pemuatan memakai *idempotent UPSERT* dan filter `DISTINCT ON` sehingga aman dijalankan ulang tanpa hitung ganda."

---

### [03:20 – 03:50] Pengujian Otomatis 22/22 Unit & Contract Tests
**[LAYAR: Tetap di Terminal VS Code.]**

> "Sebelum beralih ke tampilan dashboard, saya juga ingin menunjukkan bagaimana kami memverifikasi seluruh logika bisnis dan kontrak sistem secara otomatis melalui **22 kasus uji** yang berjalan langsung di dalam kontainer."

**[KETIK & ENTER DI TERMINAL VS CODE:]**
```bash
docker compose exec -T dashboard python -m unittest discover -s tests -v
```
> "Seluruh **22 test lulus (`OK`) dalam kurang dari 0,1 detik tanpa satu pun kegagalan maupun test yang dilewati**. Test ini mengunci hal-hal sensitif — mulai dari batas ketat signature, rumus skor pengemudi 0 sampai 100 dengan syarat minimal 10 km, jaminan bahwa data *out-of-order* tidak salah deteksi menjadi *gps_jump*, hingga kelengkapan 14 layanan Docker Compose dan 13 endpoint API."

---

### [03:50 – 04:40] Demo Live Dashboard Lokal (`http://localhost:5000`) & 3 Temuan Analitik
**[LAYAR: Pindah ke Chrome Tab 1 (`http://localhost:5000`) — scroll perlahan dari KPI atas → Peta 4 Koridor → Panel DQ & Alert BBM → Tabel Peringkat 20 Pengemudi di bawah.]**

> "Sekarang kita lihat antarmuka **Fleet Telematics Command Center** di `http://localhost:5000`. Di bagian atas terlihat seluruh **20 truk aktif berstatus Fresh di bawah 10 detik**, diikuti KPI 7 hari: `142.499` sampel valid, efisiensi `3,40 km/L`, `21` alert BBM, dan akurasi DQ `100%`.
>
> Di sebelah kiri, peta empat koridor Jawa Timur ini kami render menggunakan **vektor SVG lokal 100% offline** dari geometri jalan OSRM — jadi tidak membutuhkan API key Google Maps atau internet agar pasti berjalan di komputer dosen. Di sebelah kanan tampil tabel audit Data Quality dan *live feed* alert kehilangan BBM.
>
> Jika kita gulir ke tabel peringkat 20 pengemudi 7 hari di bagian bawah, sistem kami menghasilkan **tiga temuan analitik utama berbasis data**:
> - **Pertama**, ada kesenjangan disiplin yang sangat lebar: pengemudi terbaik `DRV-007` dan `DRV-003` meraih skor sempurna **100,00** tanpa pelanggaran, sementara pengemudi terburuk `DRV-020` hanya **53,12** dengan 1.337 poin penalti.
> - **Kedua**, perilaku mengemudi agresif berdampak langsung ke biaya operasional: `DRV-003` mencatat efisiensi **4,68 km/L**, sedangkan `DRV-020` anjlok ke **2,43 km/L** — artinya gaya agresif memboroskan bahan bakar hingga **48 persen**.
> - **Ketiga**, dengan mengisolasi **21 episode penurunan BBM saat truk diam** ke tabel `fact_fuel_alerts`, metrik efisiensi armada di `3,40 km/L` tetap bersih dan tidak terdistorsi oleh kebocoran atau pencurian BBM."

---

### [04:40 – 05:00] Kolaborasi Tim (9 GitHub Issues), Preview Vercel, & Penutup
**[LAYAR: Klik Chrome Tab 3 (`github.com/bimskuy1205/Tugas_Akhir_PID/issues` — 8 detik), lalu klik cepat Tab 4 (`tugas-akhir-pid.vercel.app` — 7 detik).]**

> "Terakhir, seluruh kolaborasi tim terdokumentasi di repositori GitHub `bimskuy1205/Tugas_Akhir_PID` dengan **9 tiket finalisasi (`F01–F09`)** yang terbagi merata 30 poin untuk saya, Shelly, dan Vico, dilengkapi skrip verifikasi satu perintah `bash scripts/run_demo_vscode.sh` serta *live preview* publik di `tugas-akhir-pid.vercel.app` untuk akses cepat.
>
> Demikian demonstrasi *end-to-end* proyek akhir PID Topik 4 Varian B dari kelompok kami. Terima kasih banyak atas perhatiannya, Pak. Wassalamualaikum warahmatullahi wabarakatuh."
