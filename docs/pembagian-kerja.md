# Panduan rapat dan pembagian kerja tim

## Ringkasan yang perlu disampaikan

Tugas ini bukan sekadar membuat dashboard. Kelompok harus membangun pipeline yang menerima data sensor virtual dari simulator buatan sendiri, mengirimnya lewat MQTT dan Kafka, memproses stream dengan Spark, menyimpan data mentah di MongoDB, memakai MySQL untuk data master, menjalankan ETL kualitas data dengan Pandas/Airflow ke warehouse star schema, lalu menampilkan hasil live dan historis melalui Flask. Semua layanan harus dapat dijalankan lokal dengan Docker Compose.

Output akhir meliputi kode dan `docker-compose.yml`, README dari clone bersih, laporan dengan hasil pengujian dan tiga temuan data yang benar-benar dihitung, slide, video demo maksimal lima menit melalui tautan unlisted, serta refleksi terpisah dari tiap anggota. Desain, contoh JSON, atau screenshot rancangan tidak membuktikan layanan sudah berjalan.

Panduan langkah demi langkah yang dapat dibagikan dan dicetak tersedia di [panduan operasional tim](panduan-operasional-tim.md). Template komunikasi progres dosen tersedia di [template progres](template-progres-dosen.md).

## Agenda rapat pertama (30–45 menit)

1. Pastikan penugasan resmi **Topik 4 Varian B — Truk Logistik**, jumlah anggota, nama/NIM, kelas, nama dosen, dan tenggat resmi.
2. Buka [README proyek](../README.md), [spesifikasi](../spec.md), dan [indeks tiket](../tickets/README.md). Tegaskan mana persyaratan dosen dan mana asumsi rancangan yang harus dikonfirmasi.
3. Sepakati satu kontrak event, zona waktu, unit, kunci unik, gejala data kotor, hasil signature, dan demo yang akan dibuktikan. Catat keputusan dan perubahan di GitHub.
4. Bagi komponen ke tiga pemilik, bukan hanya membagi penulisan laporan. Setiap pemilik membuat branch, tes, perubahan kode, bukti, dan PR.
5. Sepakati jadwal singkat dua kali seminggu, siapa reviewer untuk tiap tiket, dan siapa yang menyatukan laporan. Semua anggota harus bisa menjalankan sistem dari clone bersih.

## Pembagian awal yang disarankan

| Anggota | Pemilik utama | Mulai dari | Bukti pertama |
|---|---|---|---|
| **Bimo Satrio (A sementara)** | Compose, simulator, MQTT–Kafka, raw Mongo | T01–T03 | 20 ID kendaraan dan event yang bisa ditelusuri hingga Mongo |
| **Rekan 1 (B sementara)** | MySQL, PostgreSQL, Spark, signature, analisis | T04–T06, T11 | window, event signature batas, query warehouse |
| **Rekan 2 (C sementara)** | Pandas DQ, Airflow, Flask, paket akhir | T07–T09, T12 | DAG idempoten, metrik DQ, dashboard dari DB |

T10 (uji integrasi) dan review harus melibatkan semua orang. Ganti placeholder rekan dengan nama dan NIM setelah disepakati. Sesuaikan pembagian jika pengalaman atau beban tidak seimbang; peran A/B/C di tiket bukan identitas. Laporan dan refleksi bukan pengganti kontribusi komponen.

## Cara berbagi repo dan bekerja

Jangan mengirim folder `.scratch` atau menyalin file melalui chat sebagai sumber utama. Masing-masing clone repo GitHub secara langsung:

```bash
git clone https://github.com/bimskuy1205/Tugas_Akhir_PID.git
cd Tugas_Akhir_PID
git switch -c feat/nama-komponen
```

Setelah perubahan:

```bash
git status
git add app/ dags/ tests/ docker-compose.yml
git commit -m "Add first fleet pipeline slice"
git push -u origin feat/nama-komponen
```

Buat Pull Request di GitHub, cantumkan tiket, perintah tes dan hasil nyata, lalu minta anggota lain review. Tiap orang commit dengan akun dan identitas Git sendiri. Jangan membuat commit atas nama teman.

## Naskah singkat untuk dikirim ke dua rekan

> Teman-teman, repo tugas PID kita adalah **Topik 4B Truk Logistik**: kita harus membangun pipeline lokal dengan Docker Compose, bukan hanya menulis laporan. Kodenya mengalir dari simulator Python → MQTT → Kafka → Spark → PostgreSQL/MongoDB, lalu data historis lewat Pandas/Airflow dan terlihat di dashboard Flask. Saya sudah menyiapkan rancangan, tiket, serta MVP awal di repo; statusnya belum dianggap lulus karena Compose dan acceptance test belum dijalankan. Tolong kita rapat 30–45 menit untuk memastikan identitas kelompok/tenggat, membagi A (infrastruktur-ingestion), B (streaming-warehouse-signature), C (ETL-DQ-Airflow-dashboard), dan memilih tiket pertama. Masing-masing clone repo, buat branch dan PR dari akun sendiri, jalankan tes, simpan bukti, dan pahami kode yang dipegang. Kita tidak akan mengisi laporan dengan hasil yang belum diuji.

## Yang perlu dipaparkan saat progres

Gunakan urutan: **tujuan → diagram aliran → yang sudah benar-benar berjalan → bukti dan angka → masalah → pemilik serta target berikutnya**. Sebutkan commit/PR, perintah yang dijalankan, waktu/seed data, jumlah event aktual, layanan sehat/gagal, dan batasan. Jika belum dijalankan, tulis “belum diuji”, bukan “selesai”. Konfirmasi ke dosen jika penafsiran deadline, ambang signature, atau skema nilai berbeda dari dokumen sumber.

## Status MVP pada repo saat panduan ini ditulis

Source awal, skema, Compose, simulator, bridge, Mongo raw writer, Spark, ETL Airflow, dan Flask sudah dibuat; sebagian kode lanjutan juga ditambahkan. Ini belum berarti seluruh spesifikasi dipenuhi atau berjalan. Pada sesi ini belum berhasil menjalankan Docker Compose maupun tes Python. Periksa khususnya Docker build/startup, konektor Spark-Kafka, pemuatan backfill tujuh hari, DQ injected-vs-detected, skor/peringkat dan km/L, integrasi Airflow-dashboard, konsumsi resource, serta clone bersih. Isi laporan dan refleksi hanya dari pekerjaan serta pengujian tim yang benar-benar dilakukan.
