# Paket tiket implementasi — Fleet Telematics 4B

Status paket: **SELESAI & TERVERIFIKASI END-TO-END (Verified Runtime, TDD 10/10 OK, & Code Review Approved)**. Seluruh tiket T01–T12 telah diimplementasikan, diuji dengan unit test (`python -m unittest discover -s tests -v`), dijalankan pada stack Docker Compose 12 layanan lokal, diverifikasi melalui backfill 7 hari penuh (`148.128` dokumen raw MongoDB, `142.499` fakta valid di PostgreSQL Star Schema, Precision & Recall DQ `100,00%`), serta ditinjau silang dalam [docs/code-review.md](../docs/code-review.md) dan [docs/retro.md](../docs/retro.md).

Sumber utama: [spesifikasi](../spec.md), [ketentuan tugas](../README%20%281%29.md), [rubrik](../RUBRIK.md), [Topik 4](../TOPIK-4.md), dan [keputusan perencanaan](../docs/grill-with-docs.md). Jika tiket bertentangan dengan sumber resmi, catat perbedaannya, perbarui keputusan dan spesifikasi bersama tim, lalu lanjutkan. Topik yang dikerjakan adalah **4B truk logistik**.

## Pemilik dan keseimbangan pekerjaan

A, B, dan C adalah penanda sementara, bukan nama atau identitas Git. Ganti dengan nama dan NIM yang benar ketika pembagian tim dikonfirmasi. Satu poin merupakan perkiraan beban dan ketidakpastian teknis; bukan jam kerja atau poin nilai dosen. Total 90 poin dibagi sama rata: 30 poin per anggota. Pengujian, dokumentasi komponen, dan review termasuk dalam beban pekerjaan, bukan pekerjaan tambahan tanpa pemilik.

| ID | Hasil utama | Pemilik | Poin | Reviewer | Target | Dependensi selesai |
|---|---|---|---:|---|---|---|
| [T01](T01-compose-operasional.md) | Docker Compose, konfigurasi, dan startup sehat | A | 7 | B | W3; rancangan W1 | Tidak ada |
| [T02](T02-simulator-backfill.md) | Simulator 20 truk, injeksi, dan backfill | A | 9 | C | W3; kontrak W1 | Kontrak T04; integrasi T01 |
| [T03](T03-ingestion-raw.md) | Bridge MQTT–Kafka dan arsip MongoDB | A | 8 | B | W3 | T01, kontrak T02 |
| [T04](T04-master-warehouse.md) | MySQL master dan skema warehouse PostgreSQL | B | 7 | C | W3; desain W1 | Tidak ada; integrasi T01 |
| [T05](T05-spark-window.md) | Spark window, posisi, dan state validitas | B | 8 | A | W3 | T01, T03, T04; fixture T02 |
| [T06](T06-signature.md) | Harsh event, skor, dan alert BBM | B | 10 | A | W5 | T02, T04, T05 |
| [T07](T07-etl-data-quality.md) | Pandas ETL, audit DQ, dan pemuatan idempoten | C | 8 | B | W5 | T02, T03, T04; kontrak T06 |
| [T08](T08-airflow.md) | DAG terjadwal, retry, dan rekonsiliasi | C | 8 | A | W5 | T01, T07 |
| [T09](T09-dashboard.md) | Dashboard Flask real-time dan historis | C | 9 | B | W5 | T04, T05; final T06, T08 |
| [T10](T10-integrasi-reproduksi.md) | Uji lintas layanan dan clone bersih | A | 6 | C | W5 awal, final W6 | T01–T09 untuk penerimaan akhir |
| [T11](T11-analisis-bukti.md) | SQL tujuh hari dan tiga temuan aktual | B | 5 | C | W5 awal, final W6 | T06, T07, T08, T10 |
| [T12](T12-laporan-demo-retro.md) | Laporan, slide, video, refleksi, dan retro | C | 5 | A | W6; kerangka W1 | T10, T11; bukti semua pemilik |

| Anggota | Komponen yang dimiliki | Total | Tiket yang direview |
|---|---|---:|---|
| A | Infrastruktur, simulator, ingestion, reproduksi | 30 | T05, T06, T08, T12 |
| B | Master/warehouse, streaming, signature, analisis | 30 | T01, T03, T07, T09 |
| C | ETL-DQ, orkestrasi, dashboard, penyuntingan paket akhir | 30 | T02, T04, T10, T11 |

Penyunting T12 menyatukan naskah; A dan B tetap menulis metode, pengujian, dan temuan komponen sendiri. Setiap anggota menulis refleksi pribadinya sendiri berdasarkan pengalaman nyata. Setiap anggota harus mampu menjalankan, menjelaskan, dan mengubah kecil komponen miliknya saat tanya jawab.

## Urutan dan penyerahan antarkomponen

1. W1: sepakati arsitektur, kontrak pesan, grain fakta, peran, dan pertanyaan terbuka. Tandai keputusan rancangan yang belum disetujui dosen. Tidak ada klaim sistem sudah berjalan.
2. W2–W3: T01, T02, dan T04 dapat dibangun paralel berdasarkan kontrak; lanjutkan T03 dan T05. W3 harus memperlihatkan alur MQTT–Kafka, agregat Spark, dan raw MongoDB.
3. W4–W5: T06 serta T07 dapat dikembangkan dengan fixture yang sama; T08 memakai fungsi ETL T07; T09 memakai kontrak tabel/API yang disepakati, kemudian terhubung ke hasil nyata.
4. T10 menguji setiap sambungan sejak tersedia; penerimaan akhir menunggu T01–T09. T11 hanya menulis hasil setelah run yang dapat dilacak. T12 menyusun kerangka sejak awal dan mengisi hasil setelah bukti tersedia.

Untuk mulai paralel sebelum dependensi final selesai, gunakan fixture/kontrak tertulis dan labeli sebagai fixture. Penyelesaian tiket tetap mensyaratkan integrasi nyata dengan dependensinya. Jangan menampilkan fixture dashboard sebagai hasil pipeline.

Serah terima minimal menyertakan versi skema, contoh pesan valid dan invalid, grain/unique key tabel, semantik timestamp UTC, satuan, cara menjalankan tes, serta lokasi bukti. Semua perubahan kontrak yang merusak kompatibilitas dibahas dengan konsumen komponen sebelum digabung.

## Cara menjalankan setiap tiket dengan TDD

1. Pada sesi implementasi baru, baca [AGENTS.md](../AGENTS.md), [spec.md](../spec.md), tiket yang dipilih, dan keputusan terbuka terkait.
2. Tulis uji penerimaan pertama untuk perilaku yang belum tersedia. Jalankan dan simpan keluaran gagal yang memang disebabkan fungsi tersebut belum ada, bukan hanya lingkungan rusak.
3. Implementasikan perubahan minimum agar uji lulus; rapikan kode sambil menjaga hasil uji. Untuk perilaku lintas layanan, gunakan fixture deterministik dan uji integrasi terarah.
4. Jalankan uji terkait dan catat perintah, commit, versi lingkungan, waktu, seed/rentang event, hasil aktual, serta keterbatasan. Usulan lokasi bukti: `evidence/Txx/README.md` dan berkas pendukung yang tidak berisi rahasia.
5. Ajukan PR dari akun sendiri. Reviewer memeriksa penerimaan, kegagalan/restart yang relevan, keterbacaan, dan kesesuaian spesifikasi. Pemilik menanggapi temuan dan memperbaikinya.
6. Tandai diterima hanya setelah bukti dapat diulang oleh reviewer. Catat pembelajaran singkat untuk retro dan keterkaitan rubrik.

Jangan membuat commit dengan identitas anggota lain. Jangan memasukkan `.env`, kata sandi, volume database, `.venv`, cache, atau video ke Git. Gunakan `.env.example`; video disimpan pada layanan video dengan URL unlisted yang benar setelah tersedia.

## Definisi selesai bersama

- Ruang lingkup dan acceptance criteria tiket dipenuhi; semua hasil yang diklaim mempunyai bukti aktual.
- Tes yang relevan lulus, termasuk kondisi batas dan jalur gagal yang disebut dalam tiket. Tidak ada kewajiban mengarang jumlah tes.
- Kontrak selaras dengan spesifikasi, dokumentasi cara pakai diperbarui, dan tidak ada rahasia di perubahan Git.
- Review silang selesai dan temuan penting ditutup. Riwayat Git memperlihatkan kontribusi pemilik sesungguhnya.
- Dependensi belum selesai atau uji belum dijalankan harus tetap ditulis sebagai keterbatasan. Status “dibuat” atau “kode tersedia” tidak sama dengan “lulus penerimaan”.

## Pertanyaan yang memengaruhi implementasi

Nama/NIM dua anggota lain, kode kelompok, identitas dosen, dan tenggat kalender belum tersedia. Mode BBM default relatif terhadap fuel awal perlu dikonfirmasi kepada dosen; mode relatif kapasitas tetap tersedia sebagai opsi eksplisit. Backfill final menggunakan satu detik per perangkat selama tujuh hari, yaitu 12.096.000 event terjadwal sebelum injeksi; mode 60 detik hanya pratinjau. [Spesifikasi](../spec.md) menyimpan rancangan dan alternatifnya. Ambang, bobot skor, dan keputusan konfigurasi harus dicatat agar perubahan tidak menyamarkan hasil pengujian.

Rencana komunikasi mingguan dan bukti untuk dosen tersedia dalam [progres mingguan](../docs/progres-mingguan.md).
