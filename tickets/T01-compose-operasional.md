# T01 — Docker Compose dan operasi lokal

**Pemilik:** A (Bimo Satrio) · **Reviewer:** B · **Estimasi:** 7 poin · **Target:** rancangan W1, berjalan W3 · **Status:** Selesai & Terverifikasi (12 layanan Docker Compose sehat, Code Review Approved).

**Dependensi:** tidak ada untuk rancangan; integrasi image dan healthcheck diuji bersama pemilik komponen. Acuan: bagian 2 dan 7 [spesifikasi](../spec.md), A01/A09.

## Hasil yang harus diserahkan

Compose lokal untuk MQTT/Mosquitto, Kafka KRaft, MongoDB, MySQL, PostgreSQL, Airflow init/scheduler/webserver, bridge, raw writer, Spark, simulator, dan Flask. Sertakan `.env.example`, konfigurasi broker, volume yang tepat, healthcheck, dokumentasi startup/stop/reset, serta versi image/paket/Java/connector yang dikunci setelah smoke test. Metadata Airflow dan warehouse memakai database PostgreSQL terpisah.

## Pekerjaan

1. Sepakati port, network, nama layanan, kontrak variabel lingkungan, dan volume dengan B/C. Gambar arsitektur W1 harus menunjukkan arah aliran serta peran tiap penyimpanan.
2. Tuliskan tes konfigurasi dan smoke test koneksi minimum sebelum menambahkan konfigurasi yang dibutuhkan. Pastikan kegagalan awal memberi alasan yang dapat ditindaklanjuti.
3. Buat layanan menunggu readiness dependency melalui healthcheck/retry; jangan memakai sleep tetap sebagai jaminan kesiapan. Bedakan pekerjaan init sekali dari layanan yang terus hidup.
4. Verifikasi kombinasi Spark–Java–Kafka connector–Python, versi Airflow, executor, driver database, dan image pada mesin kelompok sebelum mengunci versi.
5. Ukur kebutuhan RAM/disk serta waktu startup dengan metode yang dicatat. Dokumentasikan reset data sebagai tindakan eksplisit terpisah dari stop biasa.

## Acceptance criteria

- **AC1:** Konfigurasi Compose valid dan seluruh layanan wajib terlihat; tidak ada pengganti SQLite, notebook tunggal, atau layanan cloud berbayar.
- **AC2:** Dengan konfigurasi contoh yang didokumentasikan, startup memberi status sehat atau kegagalan yang jelas; Airflow init dapat dijalankan ulang dengan aman.
- **AC3:** Koneksi aplikasi memakai nama layanan internal dan kredensial dari environment; kata sandi pribadi dan volume tidak masuk Git.
- **AC4:** Restart PostgreSQL/MongoDB tidak menghapus data karena lifecycle volume salah; reset yang menghapus data ditulis terang.
- **AC5:** Reviewer menjalankan smoke test kompatibilitas dan menemukan versi yang sama dengan catatan. Uji clone bersih menyeluruh diselesaikan pada T10.

## TDD, bukti, dan serah terima

Simpan keluaran tes awal gagal, tes sesudah perubahan, versi runtime, hasil healthcheck, daftar port, serta pengukuran sumber daya aktual pada bukti T01. Jangan menulis “berjalan di komputer dosen” sebelum T10 membuktikannya. Serahkan kontrak environment ke T02/T03/T05/T08/T09. Reviewer B memeriksa isolasi database, persistensi, dan konsistensi koneksi; pemilik A menutup temuan sebelum diterima.
