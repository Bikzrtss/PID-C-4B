# Audit Final & Rencana Finalisasi Proyek Akhir PID — Topik 4 Varian B (Fleet Telematics)

**Tanggal Audit & Sinkronisasi:** 4 Desember 2026  
**Repositori GitHub:** https://github.com/bimskuy1205/Tugas_Akhir_PID  
**Laporan Google Docs Aktif:** https://docs.google.com/document/d/1BhC241BjbnZ7QHqWgdMYxhLSkSoNUsGl9L9LFUN9F-0/edit  
**Preview Statis Vercel (Snapshot):** https://tugas-akhir-pid.vercel.app *(terpisah dari demo utama lokal Docker Compose)*

---

## 1. Ringkasan Eksekutif Audit

Audit silang terhadap kode sumber, `docker-compose.yml`, snapshot JSON (`17–23 November 2026`), repositori GitHub (`main`), arsip ZIP, dan Google Docs menunjukkan bahwa **fondasi teknis proyek sudah sangat kuat dan memenuhi seluruh komponen Core Stack maupun Tantangan Signature Topik 4B**. Seluruh pengujian otomatis (**22/22 test: 10 unit test domain + 12 test ETL/DQ/API/snapshot**) lulus penuh.

Namun, untuk mencapai potensi nilai **95–100/100** secara objektif sesuai `RUBRIK.md`, terdapat sejumlah celah bukti akademik (*evidence gaps*) yang wajib ditutup secara jujur dan faktual sebelum pengumpulan final:
1. Konfirmasi keseragaman NIM ketiga anggota (NIM Bimo Satrio pada sampul tertulis `245150300111060`, sedangkan di beberapa arsip awal tertulis `245150307111060`; Shelly Pasaribu tercatat `245150300111044`; NIM Vico Andhika Pratama perlu dilengkapi).
2. Bukti *commit* / *Pull Request* asli dari akun ketiga anggota (`@bimskuy1205`, `@shellyayanoya`, `@vychoophy`) serta pengisian refleksi individu nyata oleh Shelly dan Vico.
3. Rekaman video demo asli berdurasi maksimal **5 menit** (diunggah *Unlisted* lalu URL aslinya menggantikan placeholder di `video-demo.link`).
4. Pengambilan tangkapan layar eksekusi aktual langsung dari **Terminal VS Code (Git Bash / WSL)** pada folder `docs/evidence/` serta uji *re-run* DAG Airflow `fleet_daily` dari UI Airflow (`http://localhost:8080`).
5. Penghapusan berkas `.env` dari arsip `.zip` pengumpulan (**sudah diperbaiki** — ZIP kini hanya menyertakan `.env.example`).

---

## 2. Simulasi Rubrik Penilaian Dosen (Estimasi Konservatif, Bukan Nilai Resmi)

| Komponen Rubrik (`RUBRIK.md`) | Bobot Maks. | Estimasi Saat Ini (Ketua) | Target Pasca-Finalisasi (`F01–F09`) | Syarat Pengunci Nilai Penuh |
| :--- | :---: | :---: | :---: | :--- |
| **W1 — Proposal** | 7 | 6 | 7 | Bukti ketepatan waktu & status *pass/fail* dosen |
| **W3 — Checkpoint 1** | 8 | 6 | 8 | Log checkpoint bertanggal & verifikasi streaming |
| **W5 — Checkpoint 2** | 10 | 7 | 10 | Bukti *DAG run* Airflow `success` & dashboard lokal |
| **Sistem Final — Core Stack** | 25 | 23 | 25 | Uji *clone* bersih + audit DQ aktual + 14 layanan (`12` persisten + `2` *one-shot* `exit 0`) |
| **Sistem Final — Tantangan Signature** | 10 | 9 | 10 | Uji positif/negatif batas tegas *streaming* & *warehouse* |
| **Sistem Final — Reprodusibilitas** | 5 | 3 | 5 | Verifikasi jalan di komputer lain tanpa perbaikan manual |
| **Laporan Akhir** | 10 | 9 | 10 | Konsistensi NIM, bukti VS Code, & sinkronisasi `laporan.md`–GDocs |
| **Presentasi & Video Demo** | 10 | 7 | 10 | URL video $\le 5$ menit valid (*Unlisted*) + `slides.pdf` selaras |
| **Kontribusi Individu — Commit Git** | 5 | 5 *(ketua)* | 5 *(tiap anggota)* | *Commit* & PR asli dari `@bimskuy1205`, `@shellyayanoya`, `@vychoophy` |
| **Kontribusi Individu — Refleksi** | 5 | 3 | 5 | Refleksi pribadi berbasis pekerjaan aktual tiap anggota |
| **Kontribusi Individu — Tanya Jawab** | 5 | 2 | 5 | Latihan penjelasan komponen & modifikasi kecil tiap anggota |
| **TOTAL SKOR DASAR** | **100** | **80** | **95–100** | *Bonus potensial +2 s/d +5 (22 tes otomatis, skrip verifikasi) sesuai persetujuan dosen; nilai akhir maks. 100* |

---

## 3. Fakta Teknis yang Dikoreksi Agar 100% Akurat & Konsisten

* **Jumlah Layanan Docker Compose:** `docker-compose.yml` mendefinisikan **14 layanan**, terdiri atas **12 layanan persisten** (`mqtt`, `kafka`, `mongo`, `mysql`, `postgres`, `mqtt-bridge`, `raw-writer`, `simulator`, `spark`, `airflow-scheduler`, `airflow-webserver`, `dashboard`) dan **2 job inisialisasi *one-shot*** (`backfill` dan `airflow-init`) yang semestinya berakhir dengan status **`Exited (0)`** (bukan `healthy`).
* **Jumlah Endpoint Flask:** `app/dashboard.py` menyediakan **13 endpoint API/health** (`/healthz`, `/api/health`, `/api/summary`, `/api/routes`, `/api/latest`, `/api/windows`, `/api/window-kpis`, `/api/signatures`, `/api/fuel-alerts`, `/api/warehouse-summary`, `/api/driver-ranking`, `/api/fuel-economy`, `/api/dq-summary`) ditambah **1 halaman utama HTML (`/`)**.
* **Resolusi Data Live vs Backfill 7 Hari:** Simulator live (`app/simulator.py`) mengirim **1 Hz** (20 pesan/detik). Generator backfill historis 7 hari (`app/backfill.py`) menyimulasikan **8 jam operasional/hari** dengan resolusi campuran (**1 Hz** untuk 90 detik pertama guna menangkap episode *signature* dan penurunan BBM 30 detik secara presisi, dilanjutkan langkah **30 detik** untuk segmen jelajah), menghasilkan `148.128` dokumen mentah (`146.720` dasar + `1.408` duplikat) dan `142.499` baris valid pada snapshot `17–23 November 2026`.
* **Ruang Lingkup Hasil Data Quality & Estimasi Jarak:** Hasil **Precision 100% & Recall 100%** (`missing 1.395`, `duplicate 1.408`, `gps_jump 1.438`, `out_of_order 2.814`, total `7.055`) berlaku pada **skenario snapshot terverifikasi `17–23 November 2026`**, bukan klaim generalisasi mutlak untuk semua data lapangan tak terduga. Perhitungan potensi inflasi jarak `63.962,24 km` (`1.438 × 44,48 km`) adalah **estimasi analitis ilustratif**, bukan hasil eksperimen paralel tanpa karantina.
* **Pemisahan Demo Lokal vs Vercel:** Demo dan penilaian wajib merujuk ke sistem lokal Docker Compose (`http://localhost:5000` dan `http://localhost:8080`). Tautan `https://tugas-akhir-pid.vercel.app` adalah **pratinjau statis (*snapshot*)** dengan animasi GPS sisi klien, bukan koneksi langsung ke database lokal.
* **Keamanan Arsip ZIP:** Berkas `.env` kini **dikecualikan sepenuhnya** dari `Proyek_Akhir_PID_4B_FINAL.zip`; hanya `.env.example` yang disertakan.

---

## 4. Pembagian 9 Tiket Finalisasi GitHub (`F01–F09` — 30 Poin Beban / Anggota)

Tiket `F01–F09` adalah **pekerjaan finalisasi lanjutan yang nyata** (bukan atribusi ulang pekerjaan awal `T01–T12` dan tidak boleh ditutup tanpa *commit*/PR asli dari masing-masing pemilik).

| ID | Pemilik (`GitHub`) | Nama & NIM | Beban | Tugas & Bukti Penerimaan |
| :--- | :--- | :--- | :---: | :--- |
| **F01** | `@bimskuy1205` | Bimo Satrio (`245150300111060` — konfirmasi) | 10 | Audit integrasi Docker Compose dari *clone* bersih, `docker compose ps -a`, `/api/health`, log, & screenshot asli terminal VS Code (`docs/evidence/`). |
| **F02** | `@bimskuy1205` | Bimo Satrio | 10 | Finalisasi laporan akhir (`laporan.md` & Google Docs `1BhC241...`), konsistensi NIM, fakta teknis, rubrik, & *disclosure* AI. |
| **F03** | `@bimskuy1205` | Bimo Satrio | 10 | Rekam video demo asli $\le 5$ menit, unggah *Unlisted*, ganti `video-demo.link`, & finalisasi refleksi pribadi. |
| **F04** | `@shellyayanoya` | Shelly Pasaribu (`245150300111044`) | 10 | Validasi Master Data MySQL & Star Schema PostgreSQL, uji SQL 20 perangkat, 7 tanggal, *ranking* pengemudi, & `km/L`; simpan bukti & PR. |
| **F05** | `@shellyayanoya` | Shelly Pasaribu | 10 | Validasi Spark *tumbling window* 1m/15m & kasus batas positif/negatif *signature* (`-3,5`, `3,0`, `90,0`, penurunan BBM `> 10%`); log streaming & PR. |
| **F06** | `@shellyayanoya` | Shelly Pasaribu | 10 | Finalisasi materi PPT presentasi (`slides.pdf`) berbasis 3 temuan aktual, narasi presentasi, & refleksi individu asli dari akun sendiri. |
| **F07** | `@vychoophy` | Vico Andhika Pratama (`[Lengkapi NIM]`) | 10 | Uji independen ETL Pandas & rekonsiliasi 4 gangguan DQ (fixture TP/FP/FN, uji *rerun* idempoten); *commit* & PR asli. |
| **F08** | `@vychoophy` | Vico Andhika Pratama | 10 | Validasi Airflow DAG `fleet_daily` (jadwal WIB, eksekusi manual/terjadwal `success`, idempotensi 7 tanggal pada UI Airflow); bukti & PR. |
| **F09** | `@vychoophy` | Vico Andhika Pratama | 10 | Uji Dashboard lokal (`http://localhost:5000`), *smoke test* 13 endpoint API, peta 20 truk, historis 7 hari, & refleksi individu asli. |

**Distribusi Beban:** Bimo Satrio `33,33%` (`30` poin) · Shelly Pasaribu `33,33%` (`30` poin) · Vico Andhika Pratama `33,33%` (`30` poin).

### Cara Memublikasikan 9 Tiket ke GitHub Issues
Jalankan skrip siap pakai di **Terminal Git Bash di dalam VS Code**:
```bash
gh auth login
bash buat_tiket_pid_4b.sh
```
*(Atau di PowerShell: `.\buat_tiket_pid_4b.ps1` setelah `gh auth login`).*

---

## 5. Protokol Demo Asli dari Terminal VS Code (Git Bash / WSL — Bukan PowerShell)

Buka folder repositori di **Visual Studio Code**, buka menu **Terminal $\rightarrow$ New Terminal $\rightarrow$ Select Default Profile $\rightarrow$ Git Bash** (atau WSL), lalu jalankan secara bertahap:

```bash
# 1. Clone bersih & inisialisasi .env tanpa menimpa file yang sudah ada
git clone https://github.com/bimskuy1205/Tugas_Akhir_PID.git
cd Tugas_Akhir_PID
test -f .env || cp .env.example .env
git rev-parse HEAD

# 2. Validasi Compose & nyalakan 14 layanan (12 persisten + 2 one-shot init)
docker compose config --quiet
docker compose up --build -d
docker compose ps -a
docker compose logs --tail=30 backfill airflow-init

# 3. Jalankan seluruh pengujian otomatis (22 unit, ETL/DQ, & API contract tests)
docker compose exec -T dashboard python -m unittest discover -s tests -v

# 4. Verifikasi aliran live MQTT -> Kafka -> MongoDB -> Spark
docker compose logs --tail=15 simulator mqtt-bridge raw-writer spark
docker compose exec -T mongo mongosh -u fleet_app -p change-me-mongo-locally --authenticationDatabase admin fleet --quiet --eval "printjson({raw_events: db.raw_events.countDocuments(), raw_invalid: db.raw_invalid.countDocuments()})"

# 5. Verifikasi Spark window, signature, Airflow DAG, & Star Schema 7 hari
docker compose exec -T airflow-webserver airflow dags list-runs -d fleet_daily
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c 'SELECT window_minutes, COUNT(*) FROM realtime_windows GROUP BY window_minutes ORDER BY window_minutes;'
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c 'SELECT signature_type, COUNT(*) FROM realtime_signatures GROUP BY signature_type;'
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c 'SELECT COUNT(DISTINCT date_key) AS days, COUNT(*) AS rows FROM fact_driver_daily;'

# 6. Smoke test API Dashboard lokal (http://localhost:5000) & Airflow (http://localhost:8080)
curl -fsS http://localhost:5000/api/health
curl -fsS http://localhost:5000/api/dq-summary
curl -fsS http://localhost:5000/api/summary
```

> **Panduan Screenshot Asli (`Win + Shift + S`):** Pastikan panel **Explorer + Editor + Terminal VS Code** terlihat bersama dalam tangkapan layar dan simpan di `docs/evidence/` dengan nama: `01-compose.png`, `02-tests.png`, `03-stream.png`, `04-airflow.png`, `05-dq.png`, `06-warehouse.png`, `07-dashboard.png`. Jangan pernah merekam password, token, atau isi `.env`.

---

## 6. Rundown Video Demo Maksimal 5 Menit

* `00:00 – 00:25` — Perkenalan kelompok (Bimo, Shelly, Vico), Topik 4B Truk Logistik, dan diagram arsitektur.
* `00:25 – 01:05` — Tampilan VS Code Terminal Git Bash: `docker compose ps -a` (12 persisten + 2 *one-shot* `Exited (0)`) & log live simulator 20 truk.
* `01:05 – 01:50` — Bukti aliran MQTT $\rightarrow$ Kafka $\rightarrow$ MongoDB (`raw_events`) & Spark Structured Streaming (`realtime_windows` 1m/15m).
* `01:50 – 02:40` — Apache Airflow UI (`http://localhost:8080`), DAG `fleet_daily`, rekonsiliasi 4 aturan DQ (`dq-summary`), & Star Schema PostgreSQL.
* `02:40 – 03:45` — Tantangan Signature: `realtime_signatures`, skor pengemudi 0–100, & deteksi penurunan BBM `> 10%` saat berhenti (`realtime_fuel_alerts`).
* `03:45 – 04:35` — Dashboard lokal (`http://localhost:5000`): peta 4 koridor Jawa Timur, filter interaktif, & 3 temuan analitik 7 hari.
* `04:35 – 04:55` — Ringkasan kontribusi aktual ketiga anggota & penutup. Unggah *Unlisted*, uji tanpa login, lalu perbarui `video-demo.link`.

---

## 7. Checklist Final Menuju Nilai 95–100 (`0/12` — Diselesaikan Bersama Tim)

- [ ] Konfirmasi NIM resmi Bimo Satrio (`245150300111060` vs `245150307111060`), Shelly Pasaribu (`245150300111044`), dan lengkapi NIM Vico Andhika Pratama.
- [ ] Publikasikan 9 GitHub Issues (`F01–F09`) dengan `bash buat_tiket_pid_4b.sh` setelah `gh auth login`.
- [ ] Shelly (`@shellyayanoya`) menyelesaikan `F04`, `F05`, `F06` (validasi warehouse/Spark, finalisasi PPT `slides.pdf`, refleksi pribadi) via *commit*/PR asli.
- [ ] Vico (`@vychoophy`) menyelesaikan `F07`, `F08`, `F09` (validasi ETL/DQ, Airflow DAG *success*, *smoke test* dashboard, refleksi pribadi) via *commit*/PR asli.
- [ ] Bimo (`@bimskuy1205`) menyelesaikan `F01`, `F02`, `F03` (uji *clone* bersih, screenshot asli VS Code, sinkronisasi laporan, video demo $\le 5$ menit).
- [ ] Uji Docker Compose dari *clone* bersih (termasuk uji ulang di komputer anggota lain untuk membuktikan reprodusibilitas).
- [ ] Buktikan eksekusi manual/terjadwal Airflow DAG `fleet_daily` berstatus `success` dan buktikan idempotensi *re-run* pada tanggal yang sama.
- [ ] Ambil 7 screenshot eksekusi asli dari terminal VS Code (`docs/evidence/01..07*.png`).
- [ ] Rekam, unggah *Unlisted*, verifikasi dapat diputar tanpa login, dan ganti placeholder di `video-demo.link`.
- [ ] Sinkronkan `laporan.md`, Google Docs (`1BhC241...`), `slides.pdf`, dan `deliverables/Laporan_PID_4B.docx`.
- [ ] Verifikasi arsip `.zip` bebas dari `.env`, volume database, dan `.venv`.
- [ ] Latihan tanya jawab serta modifikasi kecil komponen milik masing-masing anggota.
