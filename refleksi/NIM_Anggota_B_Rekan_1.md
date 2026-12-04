# Refleksi Individu — Shelly Pasaribu (245150300111044) *(Draft — Wajib Dipersonalisasi & Di-commit dari Akun `@shellyayanoya` pada Tiket `F06`)*

- **Nama:** Shelly Pasaribu
- **NIM:** `245150300111044` *(konfirmasi sesuai data akademik)*
- **Akun GitHub:** `@shellyayanoya`
- **Peran dalam Kelompok:** Anggota B — Validasi Master Data MySQL & Star Schema PostgreSQL, Validasi Spark Structured Streaming (Window 1 & 15 Menit) & Kasus Batas Signature, serta Finalisasi Slide PPT Presentasi (`F04`, `F05`, `F06` · 30 poin finalisasi)
- **Catatan Akademik:** Lengkapi bagian kendala, bukti hasil uji pribadi, dan pembelajaran dengan pengalaman eksekusi aktual Anda, lalu ganti nama berkas menjadi `245150300111044_Shelly_Pasaribu.md` melalui *commit* & PR dari akun `@shellyayanoya`.

## 1. Kontribusi Teknis Utama
Saya bertanggung jawab atas perancangan tabel referensi MySQL (`mysql/init/01-master.sql`), pemodelan Star Schema dan view analitik di PostgreSQL (`postgres/init/02-warehouse.sql`), pemrosesan Spark Structured Streaming (`app/spark_stream.py`), serta formulasi aturan tantangan signature Topik 4B: deteksi *harsh braking* (`accel_ms2 < -3.5`), *harsh acceleration* (`accel_ms2 > 3.0`), *overspeed* (`speed_kmh > 90.0`), pengelompokan episode pelanggaran berjarak $\le 30$ detik (`driving_signature_episodes`), perhitungan skor perilaku pengemudi harian dan 7 hari, serta state machine deteksi penurunan BBM $> 10\%$ dalam window $\le 5$ menit saat kendaraan berhenti (`fuel_monitor_state`).

## 2. Kendala Teknis & Solusi yang Diterapkan
1. **Penanganan Event Terlambat dan Duplikasi pada Streaming Window:**
   Pada aliran data sensor, pesan dapat datang terlambat atau terduplikasi. Saya menerapkan `.withWatermark("event_time", "120 seconds")` dan `.dropDuplicates(["event_id"])` pada Spark Structured Streaming, serta menggunakan `max_by(col("speed_kmh"), col("event_time"))` di setiap tumbling window 1 menit dan 15 menit agar setiap truk hanya dihitung satu kali sebagai *bergerak* (`> 1 km/jam`) atau *berhenti* (`<= 1 km/jam`) berdasarkan status terakhirnya di dalam window.
2. **State Machine Deteksi Penurunan BBM Saat Berhenti:**
   Tantangan utamanya adalah memastikan penurunan BBM cepat ketika truk berhenti singkat (misalnya 30 detik) tetap terdeteksi tanpa memicu *false alarm* ketika truk sedang melaju atau mengisi ulang BBM. Saya merancang tabel state `fuel_monitor_state` yang dikunci per kendaraan (`SELECT ... FOR UPDATE`), mereset baseline ketika `speed_kmh > 1.0`, gap $> 10$ detik, perpindahan Haversine $> 30$ meter, atau ketika terjadi pengisian ulang (`fuel_l > last_fuel_l`), dan hanya menerbitkan satu alert idempoten (`alert_emitted = true`) per episode berhenti ketika `(stop_start_fuel - fuel_l) / stop_start_fuel > 0.10`.

## 3. Pembelajaran Utama dari Proyek Akhir PID
Saya mempelajari perbedaan mendasar antara pemrosesan *low-latency streaming* (yang bekerja dengan state terbatas dan watermark) dan pemrosesan *historical warehouse* (yang mengelompokkan fakta perjalanan `fact_trip`, `fact_telematics`, dan `fact_driver_daily` secara utuh untuk menjawab pertanyaan bisnis multi-hari).
