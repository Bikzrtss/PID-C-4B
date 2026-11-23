# T09 — Dashboard Flask real-time dan historis

**Pemilik:** C (Rekan 2) · **Reviewer:** B · **Estimasi:** 9 poin · **Target:** W5 · **Status:** Selesai & Terverifikasi (Dashboard Flask Command Center dengan peta 4 koridor OSRM Jawa Timur, KPI live, & analitik 7 hari).

**Dependensi:** T04/T05 untuk awal; T06/T08 untuk penerimaan akhir. Acuan: bagian 7 [spesifikasi](../spec.md), A10.

## Hasil yang harus diserahkan

Aplikasi Flask, query/API terparameterisasi, peta lokal dengan 20 marker truk, tampilan window 1/15 menit, BBM km/L, driving events/alert, tren tujuh hari, peringkat terbaik-terburuk beserta metrik, ringkasan DQ, filter, dan panduan menjalankan. Seluruh hasil final berasal dari database pipeline.

## Pekerjaan

1. Sepakati query/API berdasarkan grain T04. Tampilkan satuan, Asia/Jakarta, rentang data, last update, dan provisional/final secara jelas.
2. Peta memakai geometri/basemap lokal beratribusi, dapat dibaca tanpa API peta berbayar atau tile internet. Marker valid terakhir membedakan aktif dan stale >10 detik. Konsumsi latest_positions yang diperbarui segera dengan event_time monoton; jangan menunggu watermark 120 detik untuk marker live. Window final serta kandidat signature provisional mempunyai label berbeda.
3. Real-time memuat posisi, kecepatan rata-rata serta jumlah bergerak/berhenti, event dan alert. Historis memuat tujuh hari, driver score, penalti/100 km, jarak, jumlah tiap jenis event, dan konsumsi dengan penyebut.
4. Filter kendaraan/pengemudi/tanggal harus konsisten di tampilan terkait. Query tidak menggabungkan fakta sehingga distance_km terhitung berkali-kali.
5. Tampilkan D=0/penyebut nol sebagai tidak tersedia dan label jarak rendah D<10 km; hindari menyajikan nol sebagai hasil valid. Alert BBM dinyatakan sebagai indikasi yang perlu pemeriksaan.
6. Tangani database belum siap, data kosong, stale, dan filter tanpa hasil dengan pesan yang jujur. Fixture hanya boleh dipakai saat pengembangan dan harus dilabeli.

## Acceptance criteria

- **AC1:** Dengan run nyata, minimal 20 truk muncul pada rute realistis; tidak ada marker 0,0/invalid dan status stale berubah ketika sumber berhenti.
- **AC2:** Hasil window/API cocok dengan query PostgreSQL terarah; filter bekerja dan tidak menimbulkan penggandaan agregat.
- **AC3:** Tujuh hari histori dan ranking terbaik-terburuk memiliki metrik pembentuk yang dapat dicek ke SQL T11.
- **AC4:** Kedua signature tampil dari hasil pipeline; data kosong/NULL dan provisional tidak ditampilkan sebagai hasil final.
- **AC5:** Saat akses tile internet dimatikan, peta rute/marker dan alur demo utama tetap terbaca. Bukti menunjukkan layar dari run yang sama, bukan gambar contoh.

## TDD, bukti, dan serah terima

Awali tes query/API untuk filter, NULL, grain, dan stale sebelum koneksi UI. Tambahkan pemeriksaan manual alur utama, tampilan peta offline, dan keterbacaan label. Simpan screenshot dengan run_id/tanggal, query pembanding, hasil API dan temuan/perbaikan reviewer. Reviewer B menelusuri satu angka ranking dan satu alert sampai baris sumber. Serahkan alur demo dan batas tampilan kepada T10/T12.
