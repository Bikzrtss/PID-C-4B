# Refleksi Individu — Vico Andhika Pratama (`245150307111034`)

- **Nama Lengkap:** Vico Andhika Pratama
- **NIM:** `245150307111034`
- **Akun GitHub:** `@vychoophy`
- **Mata Kuliah / Kelas:** Pengolahan dan Integrasi Data (PID) — Kelas `PID-C` (Topik 4 Varian B: *Fleet Telematics — Truk Logistik*)
- **Peran & Tiket GitHub Issues:** Anggota 3 — Batch ETL Pandas & 4 Aturan Data Quality, Orkestrasi Apache Airflow (`fleet_daily`), Dashboard Flask (13 API), & 22 Pengujian Otomatis (`#7 / F07`, `#8 / F08`, `#9 / F09` · 30 poin)

---

## 1. Kontribusi Teknis Utama
1. **Batch ETL Pandas & Audit 4 Aturan Data Quality (`src/dags/fleet_daily.py`):**
   - Mengimplementasikan ekstraksi data mentah MongoDB secara bertahap per potongan (`CHUNK_SIZE = 5.000` dokumen) agar pemakaian memori Pandas tetap rendah meski memproses 148.128 dokumen historis 7 hari.
   - Membangun detektor objektif (tanpa mengintip *injection ledger*) untuk 4 jenis gangguan: `missing` (sensor wajib kosong → *flagged*), `duplicate` (`event_id` ganda → deduplikasi di DW), `gps_jump` (kecepatan implisit Haversine `> 160 km/jam` → karantina), dan `out_of_order` (timestamp mundur terhadap event sebelumnya → karantina), lalu merekonsiliasi TP, FP, FN, Precision, dan Recall terhadap `/data/injection-ledger.jsonl` dengan hasil **100,00% Precision & 100,00% Recall (7.055/7.055 tertangkap, 0 FP, 0 FN)**.
2. **Orkestrasi Apache Airflow (`src/dags/fleet_daily.py`, `src/docker/airflow.Dockerfile`):**
   - Mengonfigurasi DAG `fleet_daily` pada Apache Airflow 2.10.5 (`LocalExecutor`, `schedule="0 1 * * *"` zona `Asia/Jakarta`, `catchup=True`, `max_active_runs=1`, `retries=2`) beserta penyetelan ringan `PARSING_PROCESSES=1` dan `DAGBAG_IMPORT_TIMEOUT=120` agar *scheduler* dan *webserver* stabil pada mesin 2,8 GiB RAM.
3. **Dashboard Fleet Telematics Command Center & Live Snapshot (`src/app/dashboard.py`, `public/`, `vercel.json`, `scripts/export_vercel_snapshot.py`):**
   - Mengembangkan aplikasi Web Flask lokal (`http://localhost:5000`) dengan **13 endpoint API & healthcheck** plus halaman utama `/` yang merender peta vektor 4 koridor Jawa Timur memakai **SVG lokal 100% offline** (bebas API key peta eksternal).
   - Menambahkan penguncian jendela 7 hari secara dinamis pada `MAX(local_date)` di `dim_date` serta mekanisme ekspor *snapshot* terverifikasi untuk preview publik di Vercel (`https://tugas-akhir-pid.vercel.app`).
4. **Pengujian Otomatis End-to-End (`tests/test_domain.py`, `tests/test_etl_and_api.py`):**
   - Menyusun dan memvalidasi **22 kasus uji otomatis** (10 unit test rumus domain/batas ketat + 12 contract test ETL, 4 aturan DQ, struktur 14 layanan Docker Compose, 13 endpoint Flask, dan konsistensi snapshot JSON) dengan hasil **Ran 22 tests — OK (0 gagal, 0 skip)** baik di dalam kontainer maupun di host.

---

## 2. Kendala Teknis Nyata yang Dihadapi & Solusi
1. **`psycopg2.InterfaceError: cursor already closed` pada `fleet_daily.py`:**
   - *Kendala:* Terjadi *variable shadowing* karena penamaan variabel `cursor` dipakai bersamaan untuk kursor ekstraksi MongoDB dan kursor transaksi PostgreSQL di dalam satu fungsi.
   - *Solusi:* Memisahkan nama variabel kursor MongoDB menjadi `mongo_cursor`, sehingga seluruh ekstraksi dan pemuatan 7 hari (`142.499` fakta valid) tuntas tanpa error.
2. **2.604 False Positive `gps_jump` pada Event `out_of_order`:**
   - *Kendala:* Pada interval pelayaran 30 detik, ketika sebuah event datang mundur (`elapsed < 0`), penggunaan `effective_dt = 1 detik` membuat jarak jelajah normal ~500 meter terbaca seolah kecepatan `> 160 km/jam` dan memicu *false positive* `gps_jump`.
   - *Solusi:* Memprioritaskan klasifikasi `out_of_order` ketika `elapsed <= 0` dan hanya menandai `gps_jump` pada kondisi mundur jika perpindahan spasial ekstrem (`> 5.000 m`), sehingga FP `gps_jump` turun dari **2.604 menjadi 0**.
3. **Penghitungan Ganda Metrik DQ saat Airflow Re-Run & Pergeseran Jendela 7 Hari:**
   - *Kendala:* Kueri `SUM(dq_rule_metrics)` menjumlahkan seluruh `run_id` ketika tanggal yang sama dieksekusi ulang, dan jendela 7 hari berbasis `NOW()` membuat data historis tampak kosong ketika diuji di hari berbeda.
   - *Solusi:* Menambahkan CTE `WITH latest_runs AS (SELECT DISTINCT ON (interval_start) run_id FROM dq_runs ORDER BY interval_start, completed_at DESC)` di `/api/dq-summary` serta mengunci jendela 7 hari pada `MAX(local_date)` di `dim_date`.

---

## 3. Pembelajaran Utama dari Proyek Akhir PID
Melalui pengembangan lapisan ETL, Data Quality, Airflow, dan pengujian otomatis, saya belajar secara kuantitatif betapa fatalnya dampak data kotor bila lolos ke Data Warehouse: 1.438 loncatan GPS tanpa karantina akan menggelembungkan jarak armada hingga `+101,2%` dan memalsukan skor pengemudi terburuk `DRV-020` dari `53,12` menjadi `76,56`. Oleh karena itu, rekonsiliasi DQ berbasis metrik TP/FP/FN dan cakupan *unit/contract test* otomatis merupakan kunci kepercayaan terhadap hasil analitik.
