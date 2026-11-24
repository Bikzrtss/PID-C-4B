# Paket Dokumen Resmi Microsoft Word (`.docx`) & Panduan Eksekusi
## Proyek Akhir Pengolahan dan Integrasi Data (PID) — Topik 4 Varian B (Truk Logistik)

Direktori `deliverables/` menghimpun seluruh dokumen siap baca dan siap kumpul dalam format **Microsoft Word (`.docx`)** yang telah diselaraskan dengan hasil eksekusi aktual sistem (12 layanan Docker Compose, 10/10 *unit test* TDD lulus, 15/15 *endpoint* HTTP `200 OK`, Data Quality Precision & Recall 100%, serta *live preview* publik di [https://tugas-akhir-pid.vercel.app](https://tugas-akhir-pid.vercel.app)).

---

## 1. Daftar Dokumen di Dalam Folder Ini

### A. Paket Dokumen Per Milestone (MS Word `.docx` & Google Docs — Sesuai Daftar *Pass/Fail* Dosen)
* **Folder Google Drive (Seluruh Google Docs Siap Baca/Edit):** https://drive.google.com/drive/folders/1roS6BCtFoePi4wEqwnbhwZ5BiD-od0fP
1. **[`Milestone_W1_Proposal_PID_4B.docx`](Milestone_W1_Proposal_PID_4B.docx)** | [Google Docs W1](https://docs.google.com/document/d/1kGE-W6zcwsp1YtoPEHz5mhqGlw9p7_5wSP2CA0ymtPo/edit) *(Minggu 1 — Proposal · 7 Poin)*
   Memuat seluruh 4 item wajib W1: (1) Diagram arsitektur *end-to-end*, (2) Daftar lengkap 20 perangkat truk & skema pesan JSON beserta penjelasan tiap *field*, (3) Pembagian peran & jobdesk 3 anggota tim (Bimo Satrio, Shelly `@shellyayanoya`, Rekan 2), serta (4) Rincian Varian B (Truk Logistik di 4 koridor Jawa Timur), rencana 4 data kotor, dan rancangan tantangan *signature*.
2. **[`Milestone_W3_Checkpoint1_PID_4B.docx`](Milestone_W3_Checkpoint1_PID_4B.docx)** | [Google Docs W3](https://docs.google.com/document/d/14h6Vztxg0J4-Kp6ZKOuBo5AFrN314faJj0BEwCZAa0Y/edit) *(Minggu 3 — Checkpoint 1 · 8 Poin)*
   Memuat seluruh 3 item wajib W3 beserta cuplikan kode & penjelasan fungsi tiap blok: (1) Simulator Python publish ke MQTT $\rightarrow$ Kafka, (2) Spark Structured Streaming menghasilkan agregat *windowed* 1 menit & 15 menit (watermark 120s), serta (3) Arsip data mentah masuk MongoDB (`raw_events` & `raw_invalid`).
3. **[`Milestone_W5_Checkpoint2_PID_4B.docx`](Milestone_W5_Checkpoint2_PID_4B.docx)** | [Google Docs W5](https://docs.google.com/document/d/1iU2OIlY5Ys-f5BL4EgtlsQ0xzEttThQEbfnLBkD7YCo/edit) *(Minggu 5 — Checkpoint 2 · 10 Poin)*
   Memuat seluruh 4 item wajib W5 beserta kode & bukti hasil aktual: (1) Airflow DAG `fleet_daily` + ETL Pandas & rekonsiliasi 4 aturan Data Quality (Precision 100%, Recall 100%), (2) Data Warehouse Star Schema PostgreSQL terisi (`142.499` baris valid + diagram Star Schema), (3) Dashboard Flask *real-time* & historis (+ preview publik Vercel), serta (4) Tantangan *signature* (harsh/overspeed, skor pengemudi, dan 21 episode alert penurunan BBM saat berhenti).
4. **[`Milestone_W6_Final_PID_4B.docx`](Milestone_W6_Final_PID_4B.docx)** | [Google Docs W6](https://docs.google.com/document/d/1C18aO7vrVUGvM21nQSorE8wQJRcojB6iR2nfQXTX7Ms/edit) *(Minggu 6 — Final · Demo, Laporan, Slide/Video, Refleksi)*
   Memuat paket final lengkap: (1) Panduan demo penuh individu & kelompok (termasuk perbedaan PowerShell vs Terminal VS Code vs Docker), (2) Ringkasan laporan akhir & 3 temuan berbasis data 7 hari + pernyataan penggunaan AI, (3) Panduan slide & naskah video demo $\le 5$ menit, serta (4) Refleksi individu 3 anggota & matriks pemenuhan 100% `RUBRIK.md`.

### B. Laporan Akhir Lengkap & Buku Panduan Operasional
5. **[`Laporan_PID_4B.docx`](Laporan_PID_4B.docx)** | [Google Docs Laporan Akhir](https://docs.google.com/document/d/1mz7Iasov4eKXpqwRDXq1nRCM-D9zu1yVoeIdOegcLec/edit) *(Laporan Akhir Lengkap + 4 Gambar Diagram/Screenshot + Cuplikan Kode + Tabel Metrik Aktual)*
   Dokumen laporan akhir utama proyek (selaras dengan `laporan.md` di root repositori). Salinan identik juga tersedia pada [`Laporan_Sementara_PID_4B.docx`](Laporan_Sementara_PID_4B.docx).
6. **[`Panduan_PID_4B.docx`](Panduan_PID_4B.docx)** | [Google Docs Buku Panduan](https://docs.google.com/document/d/1kyKHFFF4z1hpM09OMM2awa5I_O7znAJEgn7ZdmFeK2c/edit) *(Buku Panduan Utama Tim, Pemahaman Dasar Proyek, Pengujian 0-Error, & Naskah Demo)*
   Panduan praktis dari nol bagi seluruh anggota tim: penjelasan sederhana tujuan proyek, perbedaan PowerShell vs VS Code vs Docker, peta struktur repositori GitHub, cara kolaborasi Git, langkah uji 0-error, serta simulasi tanya-jawab dosen.
7. **[`Panduan_Operasional_PID_4B.docx`](Panduan_Operasional_PID_4B.docx)**, **[`Panduan_Eksekusi_3_Kondisi_PID_4B.docx`](Panduan_Eksekusi_3_Kondisi_PID_4B.docx)**, & **[`Template_Progres_Dosen_PID_4B.docx`](Template_Progres_Dosen_PID_4B.docx)**
   Dokumen pendukung operasional dan ringkasan pelaporan mingguan.

---

## 2. Panduan Cepat Menjalankan Kode Program (PowerShell / Terminal VS Code)

Semua perintah di bawah ini dapat dijalankan baik melalui **Windows PowerShell** maupun **Terminal di dalam VS Code** (`Ctrl + ~`), dari folder root proyek (satu tingkat di atas folder `deliverables/`):

```powershell
# 1. Masuk ke folder utama proyek
cd ..

# 2. Pastikan file .env sudah ada
if (-not (Test-Path .env)) { Copy-Item .env.example .env }

# 3. Nyalakan seluruh 12 layanan Docker Compose (otomatis seeding MySQL, Star Schema, & backfill 7 hari)
docker compose up --build -d

# 4. Jalankan verifikasi lengkap 1-klik (unit test, MongoDB, Spark, MySQL, Airflow, DQ, DW, & buka browser)
.\demo_individu.ps1
```

### Pembagian Perintah Pengujian Saat Demo Kelompok (3 Orang)
* **Anggota A (Bimo Satrio — `245150307111060`):** Menjalankan `docker compose ps`, mengecek log `simulator`, `mqtt-bridge`, `raw-writer`, serta menampilkan jumlah dokumen mentah MongoDB (`raw_events`).
* **Anggota B (Shelly — `@shellyayanoya`):** Memverifikasi tabel master MySQL (`vehicles`, `drivers`, `routes`, `thresholds`), tabel agregasi Spark Streaming (`realtime_windows`, `realtime_signatures`, `realtime_fuel_alerts`), serta tabel fakta Star Schema (`fact_telematics`, `fact_trip`, `fact_driver_daily`).
* **Anggota C (Rekan 2):** Menjalankan 10 unit test TDD (`docker compose exec -T dashboard python -m unittest discover -s tests -v`), memeriksa riwayat DAG `fleet_daily` di Airflow (`http://localhost:8080`), tabel rekonsiliasi Data Quality (`dq_rule_metrics`), serta mendemokan peta dan filter interaktif Dashboard Flask (`http://localhost:5000`).

### Menghentikan Sistem Tanpa Menghapus Data
```powershell
docker compose stop
```
*(Gunakan `docker compose start` untuk menyalakan lagi dalam 15 detik, atau `docker compose down -v` bila ingin menguji ulang dari kondisi database kosong).*
