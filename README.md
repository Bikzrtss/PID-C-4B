# Proyek Akhir PID Topik 4B

Sistem Fleet Telematics untuk truk logistik dengan simulator Python dan pipeline data lokal. Kelompok terdiri dari tiga anggota.

**Status saat ini: perencanaan sampai spesifikasi dan tiket.** Sistem belum diimplementasikan atau diuji. Dokumen ini tidak menyatakan milestone teknis telah lulus.

## Mulai membaca

1. Baca [hasil telaah](docs/grill-with-docs.md) dan [spesifikasi](spec.md).
2. Bagi [tiket pekerjaan](tickets/README.md) kepada anggota A, B, dan C.
3. Gunakan [rencana progres mingguan](docs/progres-mingguan.md) untuk pemeriksaan W1, W3, W5, dan W6.
4. Baca [laporan perancangan Word](deliverables/Laporan_PID_4B.docx) dan [panduan progres serta peran tim](deliverables/Panduan_PID_4B.docx).
5. Mulai implementasi di sesi baru berdasarkan tiket masing-masing. Lanjutkan TDD, code review, dan retro dengan bukti aktual.

## Arsitektur yang direncanakan

```mermaid
flowchart LR
  S[Simulator Python 20 truk] --> M[MQTT Mosquitto]
  M --> B[Bridge]
  B --> K[Kafka]
  K --> R[Raw writer]
  R --> G[(MongoDB raw)]
  K --> P[Spark Structured Streaming]
  P --> X[(PostgreSQL realtime)]
  Y[(MySQL master)] --> E[Airflow dan ETL Pandas]
  G --> E
  P --> E
  E --> W[(PostgreSQL star schema)]
  W --> D[Flask historis]
  X --> D
```

## Sasaran penerimaan

- 20 truk, satu pesan per detik per perangkat; backfill final tujuh hari pada clock simulasi satu detik.
- Semua komponen wajib berjalan lokal melalui Docker Compose.
- Window satu dan lima belas menit, peta posisi, konsumsi BBM, skor pengemudi dan alert penurunan BBM.
- MongoDB raw, master MySQL, warehouse PostgreSQL dengan fakta dan minimal tiga dimensi.
- Data kotor sengaja disisipkan, dideteksi, ditangani, serta dibandingkan dengan ledger injeksi.
- Semua hasil dan tiga temuan laporan berasal dari pengujian aktual.

## Menjalankan sistem

Perintah menjalankan aplikasi belum tersedia pada tahap perencanaan. Tiket T01 dan T10 wajib menghasilkan docker-compose.yml dan petunjuk dari clone bersih; setelah implementasi, ganti bagian ini dengan langkah yang telah diuji. Jangan menyatakan `docker compose up` berhasil sebelum bukti uji tersedia.

## Jadwal dan pembagian

W1 proposal; W3 ingestion, Spark dan MongoDB; W5 ETL, warehouse, dashboard dan signature; W6 final. W2 dan W4 dipakai sebagai pemeriksaan internal. Tanggal kalender mengikuti pengumuman dosen, bukan tanggal yang diperkirakan.

A menangani Compose, simulator, ingestion dan reproduksi; B menangani master/warehouse, Spark, signature dan analisis; C menangani ETL-DQ, Airflow, dashboard dan penyuntingan paket akhir. Masing-masing mendapat 30 poin estimasi, review silang, dokumentasi dan kewajiban menjelaskan komponen. Lihat rincian [tiket](tickets/README.md).

## Dokumen sumber

- [Ketentuan proyek](README%20%281%29.md)
- [Rubrik](RUBRIK.md)
- [Topik 4](TOPIK-4.md)
- [Contoh laporan](245150307111060_Bimo%20Satrio_DataWarehouse.pdf)

Contoh laporan adalah acuan tampilan; teknologi SQLite dan hasil praktikum lama tidak dipakai sebagai hasil proyek ini. Sampul Word laporan mempertahankan halaman pertama contoh secara visual sesuai permintaan; judul dan identitas pada sampul tersebut perlu diganti sebelum pengumpulan kelompok.

## Penggunaan AI dan kontribusi

AI membantu penyusunan rancangan dan dokumentasi. Implementasi dan hasil belum tersedia. Setiap anggota memakai akun Git sendiri, memverifikasi pekerjaannya, dan menulis refleksi pengalaman nyata. Pernyataan penggunaan AI tetap ada pada laporan sesuai ketentuan.

## Berkas final yang harus dilengkapi

Laporan Markdown dan Word dengan bukti aktual, slides.pdf, video-demo.link berisi URL video unlisted maksimal lima menit, dan tiga refleksi individu. Video tidak diunggah ke repositori. Volume database, virtual environment dan rahasia tidak masuk Git.
