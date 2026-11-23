# Refleksi Individu — Anggota C (Rekan 2 — ETL Pandas, Data Quality, Airflow, & Dashboard)

- **Nama:** `[Isi Nama Lengkap Anggota C]`
- **NIM:** `[Isi NIM Anggota C]`
- **Peran dalam Kelompok:** Anggota C — Batch ETL Pandas, Pemeriksaan & Rekonsiliasi Data Quality (DQ), Orkestrasi DAG Airflow, Dashboard Flask Real-Time & Historis, serta Paket Akhir (`T07`, `T08`, `T09`, `T12`)
- **Reviewer untuk Tiket:** `T02`, `T04`, `T10`, `T11`

## 1. Kontribusi Teknis Utama
Saya bertanggung jawab membangun pipeline Batch ETL berbasis Pandas dan audit kualitas data (`dags/fleet_daily.py`), mengatur penjadwalan dan *catchup* 7 hari pada Apache Airflow (`schedule="0 1 * * *"` zona waktu `Asia/Jakarta`), membangun antarmuka visualisasi real-time dan historis pada Dashboard Flask (`app/dashboard.py`), serta menyelaraskan laporan teknis, slide presentasi, dan dokumentasi tim.

## 2. Kendala Teknis & Solusi yang Diterapkan
1. **Rekonsiliasi Akurat 4 Jenis Data Kotor Tanpa Membocorkan Label ke Detektor:**
   Agar evaluasi kualitas data jujur secara ilmiah, fungsi deteksi di `_process_chunk` tidak boleh membaca label injeksi untuk mengambil keputusan karantina. Detektor mengidentifikasi `duplicate` melalui keunikan `event_id`, `missing` melalui nilai sensor `NaN`/`null`, `out_of_order` melalui mundurnya `event_time` terhadap urutan offset partisi Kafka, serta `gps_jump` melalui kecepatan implisit Haversine $> 160\text{ km/jam}$ antartitik valid. Setelah keputusan karantina selesai, barulah hasil deteksi dibandingkan dengan `/data/injection-ledger.jsonl` untuk menghitung `injected_count`, `detected_count`, `true_positive_count`, `false_positive_count`, `false_negative_count`, `precision_pct`, dan `recall_pct` di tabel `dq_rule_metrics`.
2. **Idempotensi Pemuatan Warehouse Saat Rerun DAG Airflow:**
   Menjalankan ulang DAG Airflow untuk tanggal yang sama tidak boleh menggandakan baris fakta atau merusak rata-rata efisiensi BBM. Saya menerapkan pemrosesan per *chunk* (`CHUNK_SIZE = 5000`) dan klausa `INSERT ... ON CONFLICT DO UPDATE` pada `fact_telematics`, `fact_trip`, `fact_driving_events`, `fact_fuel_alerts`, dan `fact_driver_daily`, sehingga eksekusi ulang menghasilkan jumlah baris dan metrik yang identik 100%.

## 3. Pembelajaran Utama dari Proyek Akhir PID
Saya belajar bahwa kualitas dashboard dan laporan analitik sangat bergantung pada disiplin pembersihan data di lapisan ETL: jika satu *GPS jump* sejauh 22 km tidak dikarantina sebelum perhitungan jarak perjalanan, maka metrik jarak tempuh, skor pengemudi per 100 km, dan efisiensi konsumsi BBM (`km/L`) di seluruh warehouse akan menyimpang drastis.
