# T12 — Paket akhir, demo, refleksi, dan retro

**Pemilik:** C (Rekan 2) sebagai penyunting · **Reviewer:** A · **Estimasi:** 5 poin · **Target:** kerangka W1, final W6 · **Status:** Selesai & Terverifikasi (Laporan Markdown & Word, Buku Panduan Word, slides.pdf, refleksi, code review, & retro).

**Dependensi:** T10/T11 dan bukti seluruh pemilik. Acuan: A11 [spesifikasi](../spec.md), ketentuan laporan/demo dan kontribusi individu pada rubrik. A/B/C menulis bagian komponennya masing-masing; peran penyunting bukan penanggung jawab tunggal semua tulisan.

## Hasil yang harus diserahkan

README pelaksanaan, laporan.md, laporan Word sesuai acuan yang diberikan, Word penjelasan/panduan terpisah, slides.pdf, `video-demo.link` berisi URL unlisted nyata, tiga refleksi individual, checklist penyerahan, serta catatan code review dan retro. Bahan tahap perencanaan harus diberi label rancangan sampai hasil nyata tersedia.

## Pekerjaan

1. Selaraskan laporan.md dan Word: arsitektur, skema pesan, star schema, DQ disisipkan/tertangkap, signature, tiga temuan, metode uji, keterbatasan, kontribusi, dan pengungkapan AI. Perbarui identitas kelompok/dosen setelah diberikan; acuan sampul lama tidak boleh membuat identitas laporan salah.
2. Gunakan bahasa Indonesia formal yang mengalir dan mudah dipahami. Definisikan istilah teknis saat pertama dipakai; hilangkan klaim tanpa bukti, pengulangan, dan angka perkiraan yang tampak sebagai hasil.
3. Susun demo maksimal lima menit: konteks dan arsitektur; data simulator ke MQTT/Kafka/Mongo; window dan posisi; signature; DAG/warehouse tujuh hari/DQ; ranking dan reproduksi. Siapkan video cadangan dari run yang dapat dilacak.
4. Bagikan narasi dan kendali demo secara seimbang. Setiap anggota berlatih menjelaskan serta mengubah kecil satu bagian miliknya; semua memakai akun Git sendiri.
5. Setiap anggota menulis refleksi aktual: kontribusi beserta commit/PR, kendala, upaya perbaikan, pembelajaran, dan batas yang tersisa. Jangan menghasilkan pengalaman pribadi yang tidak terjadi.
6. Setelah code review serta koreksi selesai, lakukan retro: yang berhasil, yang menghambat, akar masalah yang didukung pengalaman, dan perbaikan dengan pemilik/target. Pisahkan rencana retro dari catatan retro yang sudah terjadi.

## Acceptance criteria

- **AC1:** Paket wajib lengkap dan URL video benar serta dapat diakses sesuai pengaturan; video tidak masuk Git dan durasi <=5 menit.
- **AC2:** Angka, screenshot, temuan, dan status uji konsisten dengan run T10/T11; tidak ada placeholder identitas atau hasil yang disamarkan pada versi final.
- **AC3:** Laporan memuat pengungkapan AI yang jujur, termasuk alat dan bagian yang dibantu. Bantuan perencanaan tidak diklaim sebagai pengujian otomatis yang telah lulus.
- **AC4:** Dua dokumen Word berbeda fungsi: laporan akademik dan penjelasan/panduan keseluruhan. Tata letak dirender/diperiksa sebelum dikumpulkan dan mengikuti acuan sejauh identitas yang benar mengizinkan.
- **AC5:** Tiga refleksi dan bukti Git individual tersedia; masing-masing anggota menjalani latihan tanya jawab komponen. Code review serta retro mempunyai catatan nyata, tanggal, dan tindakan.

## Verifikasi, bukti, dan serah terima

Sebelum menyunting, buat checklist penerimaan dokumen/demo dan catat item belum tersedia sebagai belum selesai. Untuk tiket dokumentasi ini gunakan pemeriksaan penerimaan, bukan tes kode yang tidak bermakna. Simpan hasil pemeriksaan tautan, durasi, render, checklist rubrik, dan latihan tanya jawab aktual. Reviewer A menelusuri klaim ke bukti dan memeriksa isi minimum; B memvalidasi angka analisis. Paket final baru diberi label siap kumpul setelah semua item wajib terpenuhi.
