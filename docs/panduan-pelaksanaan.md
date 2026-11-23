# Panduan Pelaksanaan Proyek PID Truk Logistik

Topik 4 Varian B untuk kelompok tiga mahasiswa

Panduan ini membantu kelompok memahami tujuan tugas, membagi pekerjaan secara seimbang, menunjukkan progres mingguan, dan menyiapkan pengumpulan. Rancangan teknis terdapat dalam spec.md; laporan perancangan disimpan terpisah. Identitas anggota, kode kelompok, dan tanggal tenggat perlu diisi berdasarkan informasi kelas yang sebenarnya.

## 1 Apa yang ingin dibuktikan melalui tugas ini

Tugas ini menguji kemampuan menyatukan materi PID menjadi satu sistem yang dapat digunakan dari awal sampai akhir. Sensor virtual menghasilkan data kondisi truk. Data tersebut harus dapat dikirim, disimpan, diperiksa, diolah, dan disajikan tanpa kehilangan makna ketika jumlah perangkat bertambah atau kualitas pesan memburuk.

Dalam konteks operasional, pengelola armada ingin mengetahui posisi truk, perilaku pengemudi, efisiensi bahan bakar, dan penurunan BBM yang tidak wajar. Dalam konteks akademik, dosen ingin melihat alasan pemilihan metode, konsistensi data antarbagian, kemampuan menjalankan ulang pipeline, serta penguasaan anggota terhadap pekerjaannya.

Sistem disebut siber-fisik karena data merepresentasikan kondisi benda fisik, yaitu kendaraan, meskipun seluruh sumbernya disimulasikan. MQTT dan Kafka memindahkan pesan; Spark menganalisisnya saat mengalir; MongoDB menyimpan data mentah; MySQL menyediakan referensi; Airflow dan Pandas menyiapkan data historis; warehouse menyusun pengukuran; Flask menyajikan hasilnya. Setiap komponen harus mempunyai fungsi yang dapat ditunjukkan saat demo.

## 2 Keputusan yang menjadi pegangan bersama

Varian resmi adalah 4B truk logistik, bukan 5B pada contoh catatan. Kelompok merancang 20 truk dengan satu pesan per detik. Backfill final mencakup tujuh hari pada clock simulasi satu detik, atau 12.096.000 event sebelum injeksi. Clock dapat dipercepat; kelompok tidak perlu menunggu tujuh hari nyata. Mode 60 detik hanya dipakai untuk pratinjau.

Seluruh sistem dijalankan lokal melalui Docker Compose. Data dibuat dengan simulator kelompok sendiri. Tidak ada kewajiban perangkat fisik atau layanan cloud berbayar. Penggunaan AI diperbolehkan dengan pengungkapan, sehingga mutu bahasa dan penjelasan tetap dijaga tanpa menyamarkan sumber bantuan.

Bobot nilai terdiri atas progres 25, sistem final 40, laporan dan demo 20, serta kontribusi individu 15. Bonus maksimal 5 dibatasi nilai akhir 100. Prioritas kerja adalah memenuhi syarat dasar dan milestone; fitur tambahan baru dikerjakan setelah sistem utama lulus uji.

<!-- page -->

## 3 Urutan kerja yang harus diikuti

Tahap pertama adalah grill with docs, yaitu membaca sumber dan menguji asumsi melalui pertanyaan. Jawaban yang menyangkut identitas, tenggat, atau hasil uji tidak boleh otomatis dijawab ya. Gunakan diskusi untuk membedakan ketentuan dosen dari keputusan desain kelompok. Hasil telaah tersedia pada docs/grill-with-docs.md.

Tahap kedua adalah to specs. Seluruh kesepakatan ditulis menjadi kontrak teknis yang menjelaskan input, output, aturan, kondisi batas, dan kriteria penerimaan. Hasilnya adalah spec.md. Tahap ketiga adalah to tickets, yaitu membagi kontrak tersebut menjadi pekerjaan dengan pemilik, dependensi, reviewer, dan bukti selesai. Paket tiket ada pada tickets/README.md.

Sampai tahap tiket, penyusunan bersama pada satu laptop membantu mencegah perbedaan versi arsitektur dan skema. Setelah tiket dibagi, tiap anggota dapat bekerja melalui branch sendiri di perangkat masing-masing. Perubahan kontrak bersama harus ditinjau oleh anggota yang mengonsumsi data atau API tersebut.

Implementasi dilanjutkan di sesi baru. Anggota membaca spesifikasi dan tiketnya, menulis uji yang gagal untuk perilaku yang belum tersedia, mengimplementasikan fungsi, lalu menjalankan ulang uji. Code review memeriksa perubahan dan bukti; retro merangkum hal yang berhasil, hambatan, dan tindakan perbaikan. AI dapat membantu proses, tetapi anggota tetap harus memahami kode dan hasilnya.

Perintah setup-matt-pocock dan slash command pada catatan belum tersedia di lingkungan ini. Tujuan perencanaannya telah dijalankan melalui telaah dokumen, spesifikasi, dan tiket. Keberadaan folder agent dan berkas pedoman tidak dengan sendirinya berarti paket Matt Pocock sudah terpasang.

## 4 Status hasil yang tersedia sekarang

| Hasil | Status dan pemakaian |
| --- | --- |
| Telaah persyaratan | Tersedia sebagai dasar keputusan dan asumsi |
| Spesifikasi | Tersedia untuk pegangan lintas komponen |
| Dua belas tiket | Siap dibagikan kepada pemilik sementara A, B, dan C |
| Rencana W1 sampai W6 | Tersedia sebagai target dan format pelaporan |
| Laporan Word | Rancangan dengan sampul contoh, belum laporan hasil eksperimen |
| Sistem, hasil uji, video | Belum tersedia; dikerjakan pada tahap implementasi |

Status tersebut perlu disampaikan terbuka pada pemeriksaan awal. Dokumen yang lengkap membantu kesiapan W1, tetapi kelulusan milestone tetap bergantung pada pemeriksaan dosen.

<!-- page -->

## 5 Pembagian peran yang seimbang

Pekerjaan dibagi menjadi 90 poin estimasi, masing-masing 30 poin. Poin menunjukkan beban relatif dan ketidakpastian, bukan jam kerja atau nilai dosen. Identitas A, B, dan C harus diganti dengan nama serta NIM anggota yang benar. Tidak ada pembagian yang membuat satu orang hanya menulis laporan tanpa memiliki komponen teknis.

| Anggota | Kepemilikan utama | Poin |
| --- | --- | --- |
| A | Compose, simulator, ingestion, serta reproduksi sistem | 30 |
| B | Master dan warehouse, Spark, signature, serta analisis | 30 |
| C | ETL dan kualitas data, Airflow, dashboard, serta penyuntingan paket akhir | 30 |

Anggota A memastikan data dapat dibuat dan masuk dengan benar. Anggota B memastikan data dapat dianalisis secara langsung dan tersusun dalam model pengukuran yang konsisten. Anggota C memastikan proses batch terjadwal, kualitas data terukur, dan hasil dapat dilihat pengguna. Ketiganya menulis metode dan hasil pengujian komponen masing-masing.

Distribusi tiket dan reviewer terdapat pada halaman berikut. Reviewer tidak mengambil alih kepemilikan, melainkan mencoba menjalankan bukti dan menilai apakah hasil sesuai spesifikasi. Review harus memberi masukan yang dapat ditindaklanjuti, seperti kasus batas yang belum diuji atau langkah reproduksi yang masih ambigu.

Setiap anggota memakai akun Git sendiri. Commit dibuat saat satu perubahan yang dapat dijelaskan selesai, disertai pesan yang menunjukkan tujuan perubahan. Banyaknya commit bukan satu-satunya ukuran kontribusi; kualitas komponen, review, refleksi, dan kemampuan menjawab juga dinilai. Identitas commit anggota lain tidak boleh dipakai untuk membuat pembagian tampak merata.

Apabila beban aktual berbeda jauh, kelompok menukar subpekerjaan yang belum dimulai, lalu memperbarui pemilik tiket. Kontrak dan bukti tetap dipertahankan. Adakan pertemuan singkat dua kali seminggu untuk membahas hambatan dan ketergantungan, bukan menunggu pemeriksaan dosen.

<!-- tickets -->

<!-- page -->

## 6 Progres mingguan yang layak ditunjukkan kepada dosen

### W1 Proposal dan kesepakatan

Tunjukkan varian 4B, diagram arsitektur, daftar 20 perangkat, contoh JSON, rancangan star schema, serta pembagian peran. A menjelaskan simulator dan jalur masuk, B menjelaskan pengukuran dan model data, C menjelaskan orkestrasi dan dashboard. Siapkan tautan repositori serta daftar keputusan yang masih perlu arahan dosen. Target resmi W1 adalah empat item proposal; demonstrasi pipeline belum diklaim sebagai capaian.

Contoh penyampaian: “Kami mengerjakan Varian 4B untuk dua puluh truk. Kontrak pesan dan peran sudah ditetapkan. Diagram ini menunjukkan jalur langsung dan historis. Minggu berikutnya kami membangun simulator dan ingestion; keputusan yang ingin kami pastikan adalah cara menafsirkan persentase penurunan BBM.” Gunakan kalimat ini hanya jika dokumennya sudah ditinjau bersama.

### W2 Sambungan dasar dan fixture

Target internal adalah layanan dasar sehat, master data tersedia, simulator menghasilkan lintasan yang masuk akal, dan satu event dapat dilacak dari MQTT ke Kafka serta MongoDB. B mulai Spark dengan fixture deterministik; C menyiapkan kontrak ETL dan kerangka antarmuka tanpa menyebutnya dashboard final. Tunjukkan log beridentitas event yang sama, contoh input valid dan kotor, serta hasil uji awal.

### W3 Checkpoint pertama

Tunjukkan tiga hal resmi secara langsung: simulator menerbitkan pesan melalui MQTT ke Kafka, Spark menghasilkan agregat window, dan MongoDB menyimpan raw. Tambahkan bukti jumlah perangkat serta laju kirim/terima. Hindari demo yang hanya memperlihatkan container menyala, karena itu belum membuktikan alur data. Simpan commit dan hasil uji sebelum jadwal pemeriksaan agar perubahan mendadak tidak merusak demo.

<!-- page -->

### W4 Integrasi analitik dan batch

Target internal adalah signature bekerja pada fixture batas, ETL menangani data kotor, DAG menjalankan satu hari uji, dan dashboard membaca database nyata. Periksa backfill per chunk sebelum uji penuh. Tunjukkan satu kasus harsh event, satu kasus BBM positif, kasus negatif, serta hasil rerun tanpa duplikasi. Setiap anggota melaporkan satu hasil yang dapat diulang dan satu risiko yang masih terbuka.

### W5 Checkpoint kedua

Tunjukkan empat item resmi: Airflow menjalankan ETL dengan kualitas data, star schema terisi, dashboard real-time dan historis, serta signature berjalan. Siapkan tujuh hari data dan query pengemudi terbaik maupun terburuk beserta jarak, event, dan skor. Tampilkan perbandingan gangguan yang disisipkan dengan yang tertangkap. Jalankan ulang DAG pada tanggal sama untuk membuktikan hasil tidak bertambah ganda.

### W6 Final

Lakukan gladi bersih dari clone baru pada lingkungan yang mendekati komputer dosen. Bekukan versi yang akan didemokan, lengkapi laporan berbukti, slides.pdf, URL video unlisted, dan tiga refleksi. Setiap anggota berlatih menjelaskan satu alur penuh serta mengubah kecil komponen miliknya. Sisakan waktu sebelum tenggat untuk unggah dan memeriksa akses tautan.

Jadwal resmi proyek adalah W1, W3, W5, dan W6. Sepuluh minggu pada pengantar merujuk pada materi yang telah dipelajari. Tanggal kalender belum ditetapkan dalam berkas. Pesan kelas menyebut keterlambatan dapat bernilai nol, sementara rubrik memuat setengah poin untuk item milestone yang terlambat dan kemudian lulus. Kelompok sebaiknya meminta penegasan dosen dan tetap memperlakukan tenggat final sebagai batas keras.

## 7 Format penyampaian progres

Gunakan lima bagian singkat: target minggu ini, hasil yang benar-benar selesai, bukti, hambatan dan tindak lanjut, serta target berikutnya. Lampirkan tag atau hash commit, waktu pengujian, lokasi log atau screenshot, dan pemilik. Tulis “belum diuji” untuk hal yang belum diverifikasi.

Contoh struktur pesan: “Pada W3 kami menargetkan ingestion, agregat Spark, dan penyimpanan raw. Hasil aktual: [isi tiga status]. Bukti tersedia pada [tautan commit dan log]. Kendala tersisa adalah [gejala], ditangani [anggota] dengan target [tanggal]. Berikutnya kami menyiapkan ETL dan signature.” Bagian dalam kurung siku diisi dengan fakta, bukan dikirim sebagai laporan yang sudah selesai.

<!-- page -->

## 8 Bukti yang menjaga kesesuaian rubrik

| Komponen | Bobot | Bukti yang harus disiapkan |
| --- | --- | --- |
| Progres | 25 | W1 proposal, W3 ingestion/Spark/MongoDB, W5 ETL/warehouse/dashboard/signature |
| Sistem final | 40 | Core stack dan skala 25; signature 10; reproduksi 5 |
| Laporan dan demo | 20 | Laporan berisi data dan pengungkapan AI 10; demo serta video 10 |
| Individu | 15 | Komponen dan Git 5; refleksi 5; tanya jawab 5 |

Laporan minimal memuat diagram arsitektur, skema pesan, star schema, kualitas data yang disisipkan dibandingkan yang tertangkap, hasil signature, tiga temuan berbasis data, dan pernyataan AI. Tambahkan detail lingkungan dan cara menjalankan ulang agar hasil dapat dinilai. Setiap temuan harus menjawab pertanyaan, menunjukkan angka, menyebut periode dan ukuran sampel, lalu menjelaskan maknanya secara wajar.

Tiga temuan yang disarankan adalah peringkat pengemudi berdasarkan penalti per 100 km, efisiensi BBM setelah refuel dan kehilangan dikeluarkan, serta pengaruh gangguan data pada hasil analisis. Ini rencana analisis. Kelompok tidak boleh menulis pengemudi tertentu paling aman atau mengklaim deteksi 100% sebelum query dan pengujian tersedia.

Khusus signature, tunjukkan bahwa ambang bersifat ketat: pengereman di bawah -3,5 m/s², percepatan di atas 3 m/s², dan kecepatan di atas 90 km/jam. Hitung satu episode berkelanjutan sebagai satu event. Untuk BBM, tulis penyebut persentase dan kondisi berhenti agar alert dapat diperiksa kembali. Penurunan BBM adalah dugaan yang perlu ditelusuri.

Khusus reproduksi, pengujian harus dimulai dari clone bersih dengan konfigurasi contoh. Startup, healthcheck, backfill, endpoint, cara berhenti, dan cara reset data perlu jelas. Uji restart serta rerun membuktikan keandalan yang tidak terlihat dari screenshot tunggal. Jangan mengunggah volume database, .env pribadi, atau virtual environment.

## 9 Cara menulis refleksi individu

Setiap refleksi menjelaskan komponen yang dikerjakan, keputusan penting beserta alasannya, kendala nyata, solusi dan bukti, pembelajaran, serta perbaikan berikutnya. Cantumkan tiket dan commit yang relevan. Hindari refleksi seragam yang hanya mengganti nama. Pengalaman belum dapat diisi sebelum anggota menjalankan pekerjaannya sendiri.

<!-- page -->

## 10 Alur demo maksimal lima menit

| Waktu | Tampilan dan penjelasan | Penanggung jawab |
| --- | --- | --- |
| 00.00–00.30 | Tujuan, varian, arsitektur dan 20 truk | A |
| 00.30–01.20 | Event simulator, MQTT, Kafka dan raw MongoDB | A |
| 01.20–02.20 | Window Spark, harsh event, overspeed dan alert BBM | B |
| 02.20–03.20 | DAG, DQ dan fakta warehouse | C |
| 03.20–04.20 | Peta, histori dan query pengemudi tujuh hari | B dan C |
| 04.20–05.00 | Bukti rerun, tiga temuan dan kontribusi | Semua |

Gunakan skenario deterministik agar peristiwa yang ingin diperlihatkan tidak bergantung keberuntungan. Beri label bila data memakai mode demo yang dipercepat. Video cadangan menampilkan alur yang sama dan tetap maksimal lima menit. Unggah video di luar GitHub dengan pengaturan unlisted, lalu uji tautannya dari sesi tanpa login pemilik.

## 11 Persiapan tanya jawab

Anggota A perlu menjelaskan bagaimana simulator menjaga hubungan jarak, kecepatan, percepatan, dan BBM; bagaimana duplikasi terjadi; serta apa yang dilakukan bridge ketika Kafka belum siap. Anggota B perlu menjelaskan window dan watermark, perbedaan event dengan sampel, normalisasi per 100 km, serta alasan grain fakta. Anggota C perlu menjelaskan DQ, interval DAG, UPSERT, penggunaan sumber dashboard, dan bukti rerun.

Semua anggota sebaiknya dapat menelusuri satu event dari simulator sampai dashboard. Berlatihlah menjawab mengapa suatu data ditolak, bagaimana hasil berubah bila ambang diubah, dan bagaimana mengetahui proses gagal. Menjelaskan keluaran yang salah lalu memperbaikinya lebih bernilai daripada menghafal istilah tanpa memahami perilaku sistem.

## 12 Paket yang diserahkan

Repositori harus memuat Docker Compose, README langkah dari nol, kode sumber, laporan.md, slides.pdf, tautan video, dan refleksi satu berkas per anggota. Word laporan dapat disertakan sebagai tambahan sesuai permintaan pengguna, tetapi tidak menggantikan laporan.md yang diwajibkan. Panduan ini merupakan dokumen pendamping, terpisah dari laporan akademik.

Sampul Word laporan mempertahankan halaman pertama contoh secara visual, termasuk judul dan identitas lama. Untuk pengumpulan kelompok, judul, nama, NIM, dan mata kuliah perlu diperbarui. Jangan menyatakan sampul tersebut sudah mewakili tiga anggota. Nama dosen dari contoh juga perlu dipastikan sesuai kelas proyek.

Setelah paket selesai, jalankan code review akhir terhadap kriteria penerimaan dan kelengkapan bukti. Lakukan retro singkat dengan tiga pertanyaan: apa yang membantu pekerjaan, apa yang menghambat, dan perubahan apa yang akan dilakukan pada proyek berikutnya. Simpan hasilnya berdasarkan pengalaman tim sesungguhnya.
