# Rencana progres dan pembagian kerja mingguan

Dokumen ini merupakan **rencana**, bukan laporan bahwa kegiatan telah terlaksana. Sejak rencana awal, MVP kode untuk sebagian T01–T09 telah ditulis, tetapi belum teruji runtime/integrasi dan bukan bukti tiket selesai. Pekan proyek dihitung W1–W6 mengikuti ketentuan resmi. Sepuluh minggu pada pengantar adalah materi yang telah dipelajari, bukan jadwal pengerjaan baru. Tenggat kalender belum diberikan; isi tanggal setelah dosen menetapkannya.

## Maksud dan tujuan tugas

Proyek membuktikan kemampuan mengubah data sensor menjadi informasi operasional yang dapat dipercaya. Dalam Topik 4B, sensor virtual dari 20 truk mengirim posisi, bahan bakar, dan kondisi mesin. Data diterima, disimpan apa adanya, diperiksa kualitasnya, dianalisis saat mengalir, lalu dirangkum ke riwayat tujuh hari. Dashboard membantu pembaca melihat posisi armada, perilaku pengemudi, konsumsi, dan indikasi kehilangan BBM.

Nilai pembelajarannya terletak pada hubungan antarkomponen: data kotor tidak boleh langsung menjadi kesimpulan, kirim ulang tidak boleh menggandakan fakta, dan hasil yang sama harus dapat dibangun ulang dari petunjuk. Simulator menggantikan perangkat fisik; seluruh layanan tetap lokal melalui Docker Compose. Alert penurunan BBM merupakan indikasi yang perlu pemeriksaan, bukan bukti pencurian.

## Peran yang seimbang untuk tiga anggota

| Anggota sementara | Tanggung jawab utama | Tiket / poin | Peran saat presentasi |
|---|---|---|---|
| A | Infrastruktur, simulator, MQTT–Kafka–Mongo, reproduksi | T01, T02, T03, T10 / 30 | Menunjukkan asal data, perjalanan event_id, dan cara menjalankan ulang |
| B | Master/warehouse, Spark window, signature, analisis | T04, T05, T06, T11 / 30 | Menjelaskan model data, perilaku streaming, ambang, dan makna hasil |
| C | Pandas DQ, Airflow, Flask, penyuntingan paket akhir | T07, T08, T09, T12 / 30 | Menjelaskan penanganan data kotor, orkestrasi, dan pembacaan dashboard |

A/B/C diganti dengan nama dan NIM yang benar. Poin merupakan estimasi pekerjaan, bukan nilai dosen atau hitungan jam. Setiap anggota mempunyai empat tiket utama dan empat review silang; rincian tersedia di [daftar tiket](../tickets/README.md). Menulis tes, penjelasan metode, dan bukti komponen adalah tanggung jawab pemilik. C menyatukan naskah, sedangkan A dan B tetap menulis serta memeriksa bagiannya. Refleksi tidak boleh ditulis sebagai pengalaman rekaan oleh anggota lain.

Pada awalnya satu laptop dapat dipakai untuk sesi perencanaan bersama agar spesifikasi konsisten. Sesudah tiket dibagikan, anggota bekerja melalui branch/PR masing-masing dengan akun Git sendiri dan kontrak antarkomponen yang sama. Satu laptop integrasi boleh dipakai, tetapi komponen harus dapat dijalankan ulang dari repository; riwayat commit tidak boleh direkayasa agar tampak merata.

## Jadwal W1–W6

| Pekan dan sasaran | A | B | C | Bukti yang dibawa / gerbang selesai |
|---|---|---|---|---|
| **W1 — proposal, milestone resmi 7 poin** | Rancang layanan Compose, simulator 20 ID, laju dan kontrak pesan | Rancang master, grain star schema, definisi window dan signature | Susun pemetaan DQ, DAG, dashboard, jadwal dan paket laporan | Diagram arsitektur; daftar perangkat/skema; pembagian peran; penetapan varian 4B. Serahkan spesifikasi/tiket dan daftar keputusan terbuka. Belum perlu mengaku pipeline berjalan. |
| **W2 — fondasi integrasi** | Implementasi T01/T02, mulai T03 dengan TDD | Implementasi T04, mulai T05 menggunakan fixture | Mulai T07 dengan fixture dan kerangka T09; sepakati interface ETL/T08 | Log tes awal gagal→lulus, startup layanan yang sudah tersedia, payload deterministik dan seed, migrasi/seed master, hasil sambungan awal. Laporkan komponen yang belum terhubung. |
| **W3 — checkpoint 1, milestone resmi 8 poin** | Selesaikan publish MQTT–Kafka dan arsip Mongo; dukung live 20 truk | Selesaikan window Spark 1/15 menit dan posisi valid; review ingestion | Verifikasi fixture DQ dan siapkan konsumsi historis; review simulator/master | Demonstrasi tiga item resmi: simulator→MQTT→Kafka, agregat Spark, raw MongoDB. Lacak satu event_id lintas tahap, tampilkan window aktual dan query raw. Catat jumlah/lag dari run nyata. |
| **W4 — signature dan batch** | Mulai T10 pada sambungan tersedia; perbaiki restart/backpressure | Implementasi T06: episode, skor, BBM serta tes batas | Selesaikan T07, bangun T08 dan T09 bertahap | Kasus positif/negatif signature; audit injected/detected/missed; run DAG awal; query staging/fakta; dashboard berlabel fixture bila belum terhubung. Jangan menyajikan fixture sebagai data produksi. |
| **W5 — checkpoint 2, milestone resmi 10 poin** | Jalankan integrasi dan uji rerun/restart; perbaiki kendala | Verifikasi signature di stream dan warehouse; mulai T11 pada run valid | Selesaikan DAG-DQ, star load, dashboard live/historis | Empat item resmi: Airflow ETL dengan DQ; star schema terisi; dashboard live/historis; signature berjalan. Tunjukkan tujuh tanggal, query fakta, jumlah DQ, serta alert/event yang terlacak. |
| **W6 — final** | Uji clone bersih dan reproduksi dari README; sajikan bukti kontribusi | Bekukan SQL/tiga temuan dan cek konsistensi angka; latihan tanya jawab | Satukan laporan/Word, slide/video/link; periksa kelengkapan dan koordinasi retro | Demo penuh <=5 menit; laporan.md dan Word selaras; slides.pdf; URL video unlisted; tiga refleksi; bukti Git; review dan retro aktual. Tandai batas pengujian apa adanya. |

W2 dan W4 merupakan pemeriksaan internal yang disarankan agar masalah tidak menumpuk sebelum milestone resmi. Tanggal setiap pekan, waktu pemeriksaan, dan batas unggah perlu diisi berdasarkan jadwal dosen. Karena catatan pengguna menyebut terlambat bernilai nol, perlakukan tenggat final sebagai batas keras. Rubrik juga menyebut setengah nilai untuk item milestone yang lulus terlambat pada milestone berikutnya; minta dosen menjelaskan penerapannya dan jangan mengandalkannya untuk menunda pekerjaan.

## Cara menyampaikan progres kepada dosen

Gunakan pembaruan sekitar 3–5 menit pada pemeriksaan mingguan; bila dosen memberi durasi lain, ikuti durasinya. Awali dengan hasil yang bisa dibuktikan, tunjukkan satu alur singkat, lalu nyatakan masalah dan rencana berikutnya. Angka aktual lebih berguna daripada persentase subjektif seperti “sudah 80%”.

1. **Sasaran:** sebutkan item milestone yang hendak dibuktikan dan tiket terkait.
2. **Hasil aktual:** tunjukkan demonstrasi atau query dari run yang jelas; catat commit, tanggal, seed/rentang data dan kondisi lingkungan.
3. **Bukti:** tampilkan perintah/tes, hasil kueri, log singkat, atau screenshot yang mendukung klaim. Screenshot UI sukses harus didukung isi data dan run_id.
4. **Kendala:** sebutkan perilaku yang belum sesuai, dampaknya, pemilik, dan tindakan berikutnya. Jangan menyembunyikan kegagalan di balik kata “integrasi”.
5. **Target berikutnya:** nyatakan keluaran terukur dan siapa yang mengerjakan. Akhiri dengan keputusan yang memang memerlukan arahan dosen, misalnya definisi persentase BBM.

Contoh narasi W1: “Kelompok kami mengerjakan Topik 4B, pemantauan 20 truk logistik. Minggu ini kami menyelesaikan rancangan alur MQTT–Kafka–Spark serta jalur ETL ke warehouse. Pembagian pekerjaan sudah dibagi sama rata berdasarkan estimasi 30 poin per anggota. Implementasi belum dimulai. Backfill final dirancang satu pesan per detik per perangkat selama tujuh hari. Kami ingin memastikan definisi penurunan BBM 10%; rancangan default kami menghitungnya relatif terhadap bahan bakar awal, dengan opsi relatif kapasitas tangki bila diperlukan.”

Contoh kerangka W3 yang **baru diisi setelah run nyata**: “Pada commit [SHA aktual], kami menjalankan [jumlah perangkat aktual] perangkat selama [durasi aktual]. Sebanyak [jumlah aktual] pesan diterima Kafka dan [jumlah aktual] tersimpan pada raw MongoDB. Event [ID aktual] dapat ditelusuri pada ketiganya. Spark menghasilkan window [rentang aktual] dengan [hasil aktual]. Kendala yang masih tersisa adalah [temuan], ditangani oleh [anggota] sebelum [tanggal].” Tanda kurung adalah tempat data aktual, bukan angka siap lapor.

## Format catatan pekanan yang dapat dipakai ulang

Simpan satu catatan setiap pekan di repository setelah kegiatannya benar-benar dilakukan. Usulan nama berkas: `docs/progres/Wn.md`; dokumen rencana ini tidak menjadi bukti bahwa pekan tersebut selesai.

| Kolom | Isi yang perlu ditulis |
|---|---|
| Identitas run | Pekan/tanggal, commit SHA, mesin, versi runtime, seed, rentang event time |
| Target vs hasil | Item yang ditargetkan; yang benar-benar selesai; yang belum selesai |
| Bukti terpilih | Link PR/commit, perintah tes dan hasil aktual, query/log/screenshot dengan run_id |
| Kontribusi A/B/C | Hasil komponen, review yang dilakukan, dan pembelajaran singkat tiap anggota |
| Hambatan | Gejala, dampak, penyebab yang sudah diketahui atau masih hipotesis |
| Tindak lanjut | Ticket/issue, pemilik, keluaran yang diharapkan, dan tenggat internal |
| Keputusan dosen | Pertanyaan, jawaban sebenarnya, tanggal, serta perubahan spesifikasi terkait |

## Daftar kendali rubrik dan bukti

Tabel berikut memetakan pekerjaan ke penilaian, bukan menyatakan poin telah diperoleh. Setiap item harus diberi status belum diuji/lulus/gagal beserta bukti saat implementasi.

| Komponen rubrik | Bobot | Yang harus dibuktikan | Penanggung jawab koordinasi |
|---|---:|---|---|
| W1 Proposal | 7 | Diagram, perangkat/skema pesan, peran, varian 4B | A/B/C bersama |
| W3 Checkpoint 1 | 8 | MQTT–Kafka, window Spark, raw MongoDB | A dan B; C reviewer |
| W5 Checkpoint 2 | 10 | DAG ETL-DQ, star schema terisi, dashboard live/historis, signature | C dan B; A integrasi |
| Sistem final: core stack | 25 | Seluruh stack aktif lewat Compose, 20 perangkat, laju nominal, tujuh hari, >=3 jenis data kotor terdeteksi/dilaporkan/ditangani | A/B/C pada komponennya |
| Sistem final: signature | 10 | Harsh event/BBM streaming masuk warehouse, 20 posisi realistis, ranking tujuh hari, GPS jump/out-of-order ditangani dan dihitung | B; A/C menyediakan sumber dan keluaran |
| Sistem final: reproduksi | 5 | Startup dari clone baru dan petunjuk tanpa perbaikan kode; nyatakan mesin yang benar-benar diuji | A; C mengulang |
| Laporan | 10 | Arsitektur, pesan, star schema, DQ, signature, tiga temuan berbukti dan pengungkapan AI | Semua menulis; C menyunting |
| Presentasi/demo | 10 | Alur penuh, waktu sesuai, video <=5 menit dan URL unlisted tersedia | A/B/C berbagi narasi |
| Individu, dinilai per anggota | 15 | Komponen/commit 5; refleksi nyata 5; penjelasan dan modifikasi kecil 5 | Masing-masing anggota |

Bonus maksimal +5 hanya dipertimbangkan setelah seluruh kewajiban dasar terpenuhi dan bila relevan/disetujui dosen; nilai akhir tetap dibatasi 100. Rencana ini tidak menjanjikan bonus maupun skor tertentu.

## Kebiasaan kerja dan bukti individu

- Lakukan sinkronisasi singkat dua kali seminggu untuk kontrak dan hambatan; jadikan satu sesi integrasi bersama menjelang pemeriksaan. Sesuaikan frekuensi dengan waktu anggota, bukan menambah rapat tanpa hasil.
- Batasi pekerjaan aktif agar tiap pemilik menyelesaikan dan mereview sambungan sebelum mengambil fitur tambahan. Ketika beban berubah, pindahkan ruang lingkup secara terbuka dan perbarui estimasi/tiket; total poin awal bukan alasan menolak bantuan.
- Gunakan akun Git sendiri, pesan commit yang menjelaskan perubahan, dan PR bertaut tiket. Jumlah commit bukan ukuran tunggal kontribusi; kode, tes, review, dokumentasi dan pemahaman harus terlihat.
- Simpan log/bukti yang relevan tanpa rahasia. Jangan unggah volume database, environment virtual, atau video. URL video dimasukkan setelah benar-benar tersedia.
- Catat bantuan AI pada bagian yang benar: perencanaan, penulisan, kode, pengujian, atau penyuntingan sesuai pemakaian nyata. Setiap anggota tetap memeriksa hasil dan bertanggung jawab menjelaskan bagiannya.

## Gerbang sebelum pengumpulan

Pastikan A01–A12 dalam [spesifikasi](../spec.md) telah dicatat dengan hasil aktual, masalah wajib telah diselesaikan, dan seluruh dokumen memakai angka/run yang konsisten. Backfill final adalah 12.096.000 event terjadwal sebelum injeksi pada 1 Hz/perangkat; 60 detik hanya pratinjau. Boundary chunk/hari, konteks >=5 menit, episode aktif, serta raw valid+invalid harus ikut direkonsiliasi. Nama/NIM, kode kelompok, dosen, tenggat, dan identitas sampul harus benar. Laporan Word mengikuti acuan yang diberikan; dokumen Word penjelasan terpisah memuat tujuan, cara membaca hasil, peran, jadwal dan petunjuk pemakaian. Bila pengujian tertentu belum dapat dilakukan, keterbatasannya ditulis terang; jangan menggantinya dengan klaim lulus.
