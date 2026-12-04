# Tiket Finalisasi Proyek Akhir PID 4B (`F01–F09`)

Sembilan tiket finalisasi ini membagi pekerjaan penutupan celah audit secara merata kepada ketiga anggota kelompok (**3 tiket · 30 poin estimasi beban / 33,33% per anggota**). Tiket `F01–F09` merupakan pekerjaan lanjutan yang nyata dan wajib diselesaikan melalui *commit* serta *Pull Request* asli dari masing-masing akun GitHub.

| ID | Pemilik (GitHub) | Anggota & Peran | Beban | Ringkasan Pekerjaan & Bukti Penerimaan |
| :--- | :--- | :--- | :---: | :--- |
| **F01** | `@bimskuy1205` | Bimo Satrio — Integrasi & Demo | 10 | Audit integrasi Docker Compose dari *clone* bersih (`12` persisten + `2` *one-shot* `exit 0`), `/api/health`, log, & 7 screenshot asli Terminal VS Code di `docs/evidence/`. |
| **F02** | `@bimskuy1205` | Bimo Satrio — Laporan Akhir | 10 | Sinkronisasi `laporan.md` & Google Docs (`1BhC241...`), konfirmasi NIM, akurasi jumlah layanan/endpoint, catatan resolusi backfill, & pengungkapan AI. |
| **F03** | `@bimskuy1205` | Bimo Satrio — Video Demo | 10 | Rekam video demo end-to-end $\le 5$ menit, unggah *Unlisted*, verifikasi akses tanpa login, ganti `video-demo.link`, & finalisasi refleksi pribadi. |
| **F04** | `@shellyayanoya` | Shelly Pasaribu (`245150300111044`) — Warehouse | 10 | Uji Master Data MySQL & Star Schema PostgreSQL (20 truk, 7 hari, *ranking* pengemudi, `km/L`); simpan bukti SQL aktual & ajukan PR. |
| **F05** | `@shellyayanoya` | Shelly Pasaribu — Spark & Signature | 10 | Validasi Spark *window* 1m/15m dan kasus batas positif/negatif *signature* (`-3,5`, `3,0`, `90,0`, BBM `> 10%`); simpan log streaming & ajukan PR. |
| **F06** | `@shellyayanoya` | Shelly Pasaribu — Slide PPT & Refleksi | 10 | Finalisasi materi presentasi (`slides.pdf`) selaras dengan 3 temuan aktual 7 hari & tulis refleksi pribadi berdasarkan pekerjaan aktual. |
| **F07** | `@vychoophy` | Vico Andhika Pratama — ETL & Data Quality | 10 | Uji independen ETL Pandas & rekonsiliasi 4 gangguan DQ (TP/FP/FN/Precision/Recall & uji *rerun* idempoten); simpan bukti & ajukan PR. |
| **F08** | `@vychoophy` | Vico Andhika Pratama — Airflow DAG | 10 | Validasi eksekusi manual/terjadwal Airflow DAG `fleet_daily` (`Asia/Jakarta`) berstatus `success` dan bukti idempotensi 7 tanggal di UI Airflow. |
| **F09** | `@vychoophy` | Vico Andhika Pratama — Dashboard & Refleksi | 10 | *Smoke test* 13 endpoint API + halaman utama `http://localhost:5000`, verifikasi peta 20 truk & historis 7 hari, serta tulis refleksi pribadi. |

## Publikasi Otomatis ke GitHub Issues
Jalankan dari **Terminal Git Bash di VS Code** setelah `gh auth login`:
```bash
bash buat_tiket_pid_4b.sh
```
