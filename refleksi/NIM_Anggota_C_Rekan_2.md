# Refleksi Individu — Vico Andhika Pratama *(Draft — Wajib Dilengkapi NIM, Dipersonalisasi, & Di-commit dari Akun `@vychoophy` pada Tiket `F09`)*

- **Nama:** Vico Andhika Pratama
- **NIM:** `[Lengkapi NIM Resmi]`
- **Akun GitHub:** `@vychoophy`
- **Peran dalam Kelompok:** Anggota C — Uji Independen ETL Pandas & Rekonsiliasi 4 Aturan Data Quality, Validasi Airflow DAG `fleet_daily` & Idempotensi Historis, serta *Smoke Test* Dashboard Lokal & API (`F07`, `F08`, `F09` · 30 poin finalisasi)
- **Catatan Akademik:** Lengkapi NIM resmi, bukti hasil uji pribadi, kendala, dan pembelajaran sesuai pekerjaan aktual Anda, lalu ganti nama berkas menjadi `<NIM>_Vico_Andhika_Pratama.md` melalui *commit* & PR dari akun `@vychoophy`.

## 1. Kontribusi Teknis Utama
Saya bertanggung jawab membangun pipeline Batch ETL berbasis Pandas dan audit kualitas data (`dags/fleet_daily.py`), mengatur penjadwalan dan *catchup* 7 hari pada Apache Airflow (`schedule="0 1 * * *"` zona waktu `Asia/Jakarta`), membangun antarmuka visualisasi real-time dan historis pada Dashboard Flask (`app/dashboard.py`), serta menyelaraskan laporan teknis, slide presentasi, dan dokumentasi tim.

## 2. Kendala Teknis & Solusi yang Diterapkan
1. **Rekonsiliasi Akurat 4 Jenis Data Kotor Tanpa Membocorkan Label ke Detektor:**
   Agar evaluasi kualitas data jujur secara ilmiah, fungsi deteksi di `_process_chunk` tidak boleh membaca label injeksi untuk mengambil keputusan karantina. Detektor mengidentifikasi `duplicate` melalui keunikan `event_id`, `missing` melalui nilai sensor `NaN`/`null`, `out_of_order` melalui mundurnya `event_time` terhadap urutan offset partisi Kafka, serta `gps_jump` melalui kecepatan implisit Haversine $> 160\text{ km/jam}$ antartitik valid. Setelah keputusan karantina selesai, barulah hasil deteksi dibandingkan dengan `/data/injection-ledger.jsonl` untuk menghitung `injected_count`, `detected_count`, `true_positive_count`, `false_positive_count`, `false_negative_count`, `precision_pct`, dan `recall_pct` di tabel `dq_rule_metrics`.
2. **Idempotensi Pemuatan Warehouse Saat Rerun DAG Airflow:**
   Menjalankan ulang DAG Airflow untuk tanggal yang sama tidak boleh menggandakan baris fakta atau merusak rata-rata efisiensi BBM. Saya menerapkan pemrosesan per *chunk* (`CHUNK_SIZE = 5000`) dan klausa `INSERT ... ON CONFLICT DO UPDATE` pada `fact_telematics`, `fact_trip`, `fact_driving_events`, `fact_fuel_alerts`, dan `fact_driver_daily`, sehingga eksekusi ulang menghasilkan jumlah baris dan metrik yang identik 100%.

## 3. Pembelajaran Utama dari Proyek Akhir PID
Saya belajar bahwa kualitas dashboard dan laporan analitik sangat bergantung pada disiplin pembersihan data di lapisan ETL: jika satu *GPS jump* sejauh 22 km tidak dikarantina sebelum perhitungan jarak perjalanan, maka metrik jarak tempuh, skor pengemudi per 100 km, dan efisiensi konsumsi BBM (`km/L`) di seluruh warehouse akan menyimpang drastis.
