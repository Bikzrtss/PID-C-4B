# Retrospektif Tim (Retro) — Proyek Akhir PID Topik 4B (Truk Logistik)

Dokumen ini mencatat hasil pelaksanaan tahap **6. Retro** setelah seluruh rangkaian `1. Grill with docs -> 2. To spec -> 3. To tickets -> 4. Implement -> 5. Code review -> 6. Retro` diselesaikan dan diverifikasi pada stack Docker Compose lokal.

---

## 1. Apa yang Berjalan Sangat Baik (*What Went Well*)

1. **Alur Spesifikasi ke Tiket (*Spec-Driven & TDD Workflow*):**
   Menyelesaikan sesi tanya-jawab kebutuhan (*grill with docs*), membekukan kontrak teknis di `spec.md`, lalu memecahnya menjadi 12 tiket berimbang (masing-masing 30 poin untuk Anggota A, B, dan C) mencegah konflik nama field JSON, satuan, maupun skema tabel antar-anggota.
2. **Pemisahan Ground-Truth Ledger dari Payload Produksi:**
   Menyimpan label injeksi data kotor di `/data/injection-ledger.jsonl` (terpisah dari payload JSON yang dikirim ke MQTT/Kafka) membuat detektor di Spark dan Pandas benar-benar bekerja berdasarkan aturan fisik dan statistik, sekaligus memungkinkan perhitungan *True Positive (TP)*, *False Positive (FP)*, *False Negative (FN)*, *Precision*, dan *Recall* secara eksak.
3. **Optimasi Stack Docker Compose untuk Laptop Mahasiswa/Dosen:**
   Penggunaan `apache/kafka-native:3.9.0` (KRaft tanpa ZooKeeper), pembatasan memori JVM Spark (`-Xmx384m`), cache WiredTiger MongoDB (`0.25 GB`), dan buffer pool MySQL (`64 MB`) membuat seluruh 12 layanan dapat berjalan serentak di laptop dengan alokasi RAM Docker < 2,2 GB tanpa kegagalan *Out-Of-Memory*.
4. **Geometri Jalan Nyata Tanpa Ketergantungan API Berbayar:**
   Menyimpan 4 koridor jalan nyata Jawa Timur hasil OSRM/OpenStreetMap (`Surabaya–Malang`, `Surabaya–Probolinggo`, `Surabaya–Jombang`, `Surabaya–Tuban`) secara lokal membuat peta dashboard selalu dapat dirender 100% secara offline di komputer mana pun.

---

## 2. Kendala yang Dihadapi & Pembelajaran (*What Could Be Improved & Lessons Learned*)

1. **Konsistensi Urutan Waktu (*Event Time*) vs Urutan Partisi (*Offset*):**
   Pada awalnya, pergeseran timestamp mundur (`out_of_order`) di sekitar batas awal hari berisiko menggeser event ke tanggal lokal sebelumnya atau bertabrakan dengan baseline sampel pertama kendaraan. Pembelajaran: tetapkan sampel pertama (`tick == 0`) sebagai titik jangkar valid dan pastikan evaluasi urutan waktu dilakukan terhadap sampel valid terakhir per kendaraan (`previous_events[vehicle_id]`).
2. **Pemisahan Konsumsi BBM Bergerak dari Kehilangan BBM Saat Berhenti:**
   Jika efisiensi BBM (`km/L`) dihitung dari selisih `fuel_awal - fuel_akhir` harian secara mentah, maka truk yang mengalami pencurian/penurunan BBM saat berhenti (`> 10%` dalam `<= 5 menit`) akan terlihat seolah-olah sangat boros mesinnya. Pembelajaran: hanya akumulasikan `fuel_consumed_l` pada segmen perjalanan bergerak yang valid (`speed_kmh > 1.0` dan perpindahan Haversine valid), serta pisahkan penurunan saat diam ke `fact_fuel_alerts`.
3. **Kesiapan Data Historis 7 Hari Saat Booting Pertama (*Clean Clone Reproducibility*):**
   Agar dosen atau penguji langsung melihat data historis 7 hari begitu `docker compose up --build -d` selesai dijalankan (tanpa harus menunggu scheduler Airflow tengah malam selama 7 hari kalender), layanan `backfill` otomatis dijalankan satu kali saat inisialisasi untuk membangkitkan 7 hari telemetri ke MongoDB `raw_events` dan menjalankan pipeline ETL `load_fleet_day` untuk ke-7 tanggal tersebut.

---

## 3. Rencana Tindak Lanjut Saat Demo & Tanya Jawab Dosen

- **Anggota A (Bimo Satrio):** Menunjukkan arsitektur Docker Compose (`docker compose ps`), log simulator 20 truk & bridge MQTT-Kafka, penelusuran `event_id` yang sama dari MQTT $\rightarrow$ Kafka $\rightarrow$ MongoDB `raw_events`, serta mekanisme idempotensi dan clean reset.
- **Anggota B (Rekan 1):** Menjelaskan skema MySQL master, pemrosesan Spark Structured Streaming (watermark 120s, window 1 & 15 menit), logika state `fuel_monitor_state` untuk deteksi kehilangan BBM saat berhenti, rumus skor perilaku pengemudi, serta kueri SQL 7 hari pada Star Schema PostgreSQL.
- **Anggota C (Rekan 2):** Menjelaskan DAG Airflow `fleet_daily`, logika pendeteksian dan karantina 4 jenis data kotor di Pandas (`missing`, `duplicate`, `gps_jump`, `out_of_order`), rekonsiliasi metrik `dq_rule_metrics`, serta demonstrasi interaktif Dashboard Flask (`http://localhost:5000`) dan Airflow UI (`http://localhost:8080`).
