# Pedoman proyek

Topik resmi adalah 4B Fleet Telematics untuk truk logistik. README (1).md, RUBRIK.md, dan TOPIK-4.md menjadi sumber persyaratan. Jangan menggunakan Topik 5B dari contoh catatan.

Tahap saat ini: seluruh alur `1. Grill with docs -> 2. To spec -> 3. To tickets -> 4. Implement -> 5. Code review -> 6. Retro` telah diselesaikan dan diverifikasi secara end-to-end pada Docker Compose lokal. Seluruh klaim pada laporan dan dashboard didukung oleh angka aktual dari eksekusi nyata.

Gunakan simulator sendiri, layanan lokal Docker Compose, MQTT, Kafka, Spark Structured Streaming, MongoDB, MySQL, Pandas, Airflow, PostgreSQL warehouse, dan Flask. Jangan mengganti stack wajib dengan SQLite atau notebook tunggal.

Untuk implementasi, baca spec.md dan tiket terkait. Tulis uji penerimaan yang gagal terlebih dahulu, implementasikan, jalankan uji, lalu catat bukti. Setiap anggota memakai akun Git sendiri; jangan merekayasa identitas commit. Rahasia dan volume database tidak boleh masuk Git.

Laporan harus menyatakan bantuan AI secara jujur. Angka eksperimen, screenshot, tiga temuan, dan refleksi individu harus berasal dari pelaksanaan nyata.
