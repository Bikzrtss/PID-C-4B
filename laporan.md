# Laporan Perancangan Sistem Telematika Truk Logistik

Topik 4 Varian B Proyek Akhir Pengolahan dan Integrasi Data

Dokumen ini menjelaskan rancangan pipeline untuk memantau 20 truk logistik, menilai perilaku pengemudi, dan mendeteksi penurunan bahan bakar ketika kendaraan berhenti. Tahap yang telah diselesaikan adalah telaah persyaratan, spesifikasi, dan pembagian tiket. Pengujian sistem serta analisis hasil akan ditambahkan setelah implementasi.

## 1 TUJUAN

Proyek ini bertujuan membangun alur pengolahan data yang utuh, mulai dari sensor virtual hingga informasi yang dapat dipakai untuk mengevaluasi operasi armada. Data posisi, kecepatan, bahan bakar, dan mesin dihasilkan oleh simulator Python, dikirim melalui jaringan pesan, disimpan dalam bentuk mentah, lalu diolah melalui jalur streaming dan batch.

Melalui proyek ini, kelompok menunjukkan bahwa data dari banyak perangkat dapat diintegrasikan secara konsisten. Keberhasilan tidak hanya dinilai dari tampilan dashboard, tetapi juga dari kualitas data, ketepatan aturan analisis, keterulangan proses, dan kemampuan setiap anggota menjelaskan komponen yang dikerjakannya.

## 2 MATERI DAN SOURCE CODE

Persyaratan bersumber dari README proyek, rubrik penilaian, dan berkas Topik 4. Varian yang dikerjakan adalah truk logistik. Catatan yang menyebut Topik 5B tidak menjadi dasar pemilihan varian. Contoh laporan DataWarehouse digunakan untuk mengikuti susunan bagian dan tampilan akademik; penggunaan SQLite dan hasil praktikum pada contoh tidak dipindahkan ke proyek ini.

Repositori proyek: https://github.com/bimskuy1205/Tugas_Akhir_PID. Spesifikasi teknis berada pada spec.md dan rincian penugasan berada pada direktori tickets. Dokumen perencanaan disusun pada satu lingkungan kerja sebelum tugas implementasi dibagikan kepada tiga anggota.

## 3 LINGKUNGAN PENGERJAAN

| Komponen | Rancangan penggunaan |
| --- | --- |
| Simulator | Python, 20 truk, satu pesan per detik per truk |
| Ingestion | Mosquitto MQTT, bridge Python, Kafka |
| Pemrosesan langsung | Spark Structured Streaming, window 1 dan 15 menit |
| Penyimpanan sumber | MongoDB untuk raw, MySQL untuk master |
| Batch dan warehouse | Airflow, Pandas, PostgreSQL dengan star schema |
| Penyajian | Flask untuk peta, peringatan, dan analisis historis |
| Reproduksi | Docker Compose lokal, konfigurasi contoh tanpa rahasia |

Versi image, dependensi Python, Java, serta konektor Spark dan Kafka akan dikunci setelah uji kompatibilitas pada tiket integrasi. Kebutuhan RAM, CPU, dan ruang penyimpanan dilaporkan berdasarkan pengukuran. Seluruh komponen wajib tetap dapat berjalan tanpa layanan cloud berbayar.

## 4 EXTRACT

Jalur pengambilan data dimulai dari simulator yang menerbitkan JSON ke MQTT. Bridge meneruskan pesan ke Kafka. Consumer arsip menyimpan payload asli dan metadata penerimaan ke MongoDB, sedangkan Spark membaca topic yang sama untuk analisis langsung. Master kendaraan, pengemudi, rute, penugasan, dan ambang aturan disimpan di MySQL.

![Arsitektur pipeline](docs/arsitektur.png)

Setiap pesan wajib memuat device_id, device_type, vehicle_id, timestamp, dan data. Identitas event, urutan perangkat, pengemudi, rute, serta perjalanan ditambahkan agar duplikasi dan penelusuran dapat ditangani. Waktu event ditulis dalam UTC; hari analisis pengemudi mengikuti Asia/Jakarta.

```json
{
  "schema_version": 1,
  "event_id": "contoh-id-unik-bukan-hasil-uji",
  "device_id": "TRK-014",
  "device_type": "telematics",
  "vehicle_id": "TRK-014",
  "driver_id": "DRV-014",
  "route_id": "RTE-01",
  "trip_id": "TRIP-014-001",
  "sequence_no": 42,
  "timestamp": "2026-11-20T09:15:02Z",
  "produced_at": "2026-11-20T09:15:02Z",
  "data": {
    "lat": -7.9666, "lon": 112.6326,
    "speed_kmh": 54.2, "fuel_l": 212.5,
    "fuel_pct": 70.83, "engine_temp_c": 91.0,
    "rpm": 1600, "accel_ms2": 0.2
  }
}
```

Contoh tersebut merupakan ilustrasi kontrak pesan, bukan bukti bahwa simulator sudah berjalan. Kapasitas tangki untuk contoh adalah 300 liter. Geometri rute final harus mengikuti ruas jalan nyata dan disimpan lokal dengan atribusi sumber. Backfill final mencakup tujuh hari pada clock simulasi satu detik, yaitu 12.096.000 pesan sebelum injeksi gangguan. Pembuatan data dilakukan bertahap agar penggunaan memori terkendali.

## 5 PROFILING DAN TRANSFORM

Data mentah dipertahankan untuk kepentingan audit. Transformasi memeriksa struktur, kelengkapan, tipe numerik, waktu, domain fisik, urutan pesan, dan konsistensi bahan bakar terhadap kapasitas tangki. Rentang normal operasional dibedakan dari rentang fisik valid agar perilaku berisiko tetap dapat terdeteksi. Sebagai contoh, kecepatan di atas 90 km/jam dapat menjadi overspeed tanpa langsung dianggap data rusak.

| Gangguan | Pendeteksian dan penanganan |
| --- | --- |
| Nilai hilang | Karantina analisis yang memerlukan field tersebut; jangan mengisi sensor dengan nol |
| Pesan duplikat | Pertahankan raw pada offset berbeda; event_id diproses sekali di sink analitik |
| GPS jump | Hitung kecepatan implisit antartitik valid; di atas 160 km/jam ditandai invalid |
| Pesan tidak berurutan | Urutkan dalam toleransi 120 detik; yang melampaui batas diaudit dan direkonsiliasi batch |

Persentase injeksi dapat diatur. Rancangan awal menggunakan missing 1%, duplicate 1%, GPS jump 1%, dan out-of-order 2%, tetapi angka aktual harus berasal dari manifest generator. Satu event dapat memiliki beberapa label gangguan sehingga jumlah per jenis tidak sama dengan jumlah event unik. Detector tidak boleh membaca label ground truth dari simulator.

Laporan kualitas harus mencatat jumlah gangguan yang disisipkan, terdeteksi dengan benar, terlewat, dan salah ditandai. Recall dihitung sebagai TP dibagi TP ditambah FN; precision sebagai TP dibagi TP ditambah FP. Bila penyebut nol, hasil ditulis tidak tersedia. Tabel berikut disiapkan untuk hasil pengujian, bukan sebagai klaim capaian.

| Jenis gangguan | Disisipkan | TP | FN | FP |
| --- | --- | --- | --- | --- |
| Missing | Belum diuji | Belum diuji | Belum diuji | Belum diuji |
| Duplicate | Belum diuji | Belum diuji | Belum diuji | Belum diuji |
| GPS jump | Belum diuji | Belum diuji | Belum diuji | Belum diuji |
| Out-of-order | Belum diuji | Belum diuji | Belum diuji | Belum diuji |

Rekonsiliasi jumlah raw mencakup pesan valid maupun malformed. Setiap run mempunyai disposisi eksklusif accepted, quarantined, duplicate_excluded, atau late_excluded. Laporan streaming dan batch dipisahkan karena pesan yang terlambat untuk streaming masih dapat dipakai pada pemrosesan historis.

## 6 FEATURE ENGINEERING WAKTU

Timestamp UTC dikonversi ke Asia/Jakarta untuk membentuk tanggal operasi, jam, hari, dan identitas window. Agregasi satu menit memberi gambaran perubahan cepat, sedangkan agregasi lima belas menit merangkum kondisi yang lebih stabil. Setiap window menampilkan kecepatan rata-rata dan jumlah kendaraan bergerak atau berhenti berdasarkan status terakhirnya.

Watermark 120 detik menjadi toleransi event terlambat pada rancangan streaming. Posisi terkini diperbarui melalui jalur terpisah dan hanya menerima timestamp yang lebih baru. Dengan demikian, peta tidak harus menunggu window selesai. Dashboard membedakan keluaran sementara dari keluaran final agar pengguna memahami bahwa event terlambat dapat memengaruhi agregat.

## 7 STAR SCHEMA

Warehouse menggunakan PostgreSQL dengan tabel fakta sebagai pusat pengukuran dan tabel dimensi sebagai konteks. Lima dimensi yang direncanakan adalah kendaraan, pengemudi, tanggal, lokasi, dan rute. Natural key unik digunakan untuk mencari surrogate key. Koreksi atribut kendaraan memakai SCD1; nilai kapasitas tangki yang dipakai aturan ikut disimpan pada fakta.

![Rancangan star schema](docs/star-schema.png)

| Tabel fakta | Grain dan ukuran utama |
| --- | --- |
| fact_trip | Satu perjalanan untuk satu pengemudi dan satu hari lokal; jarak serta pemakaian BBM valid |
| fact_driving_event | Satu episode braking, acceleration, atau overspeed; event_id unik |
| fact_alert | Satu episode dugaan kehilangan BBM; nilai awal, akhir, persentase, dan lokasi |
| fact_driver_daily | Satu pengemudi per tanggal; jarak, jumlah event, penalti, dan skor |

Simulator mengakhiri trip ketika pengemudi atau hari lokal berubah. Perhitungan jarak yang melewati tengah malam dipotong pada batas hari. Episode perilaku diatribusikan pada waktu mulainya, sedangkan alert BBM pada deteksi pertamanya. Konteks minimal lima menit dan state episode dibawa melintasi chunk atau batas hari untuk mencegah peristiwa hilang dan hitungan ganda.

## 8 LOAD

Airflow mengorkestrasi ekstraksi MongoDB, pengayaan master MySQL, transformasi Pandas, pemuatan dimensi, pemuatan fakta, dan validasi sebelum hasil dipublikasikan. Jadwal direncanakan pukul 01.00 Asia/Jakarta, dengan target data hari sebelumnya dari pukul 00.00 hingga sebelum 00.00 hari berikutnya. Interval bisnis ini ditentukan eksplisit agar tidak bergeser menjadi 01.00 sampai 01.00.

Pemuatan menggunakan chunk, staging, transaksi, unique constraint, dan UPSERT. Menjalankan ulang tanggal yang sama tidak boleh menambah fakta duplikat. MongoDB memakai unique key topic, partition, dan offset untuk membedakan retry penyimpanan dari pesan duplikat pada input. Checkpoint Spark disimpan pada volume; replay historis dipisahkan dari stream live.

## 9 VALIDASI

Validasi mencakup alur data, integritas warehouse, aturan signature, ketepatan waktu, serta kemampuan dijalankan ulang. Setiap hasil harus menyertakan input, keluaran, waktu pengujian, commit yang diuji, dan lokasi bukti. Status belum diuji tidak boleh diganti menjadi lulus hanya karena kode atau konfigurasi telah tersedia.

| Kelompok uji | Bukti yang diwajibkan | Status |
| --- | --- | --- |
| Skala dan ingestion | 20 perangkat, laju kirim/terima, event yang dapat ditelusuri sampai MongoDB | Belum diuji |
| Streaming dan DQ | Window 1/15 menit, fixture batas, hitungan injeksi dan penanganan | Belum diuji |
| Signature | Harsh event, overspeed, skor, serta alert BBM pada kasus positif dan negatif | Belum diuji |
| Warehouse | Tujuh tanggal, dimensi unik, nol orphan key, fakta signature terisi | Belum diuji |
| Reproduksi | Clone bersih, startup, restart, pengulangan DAG tanpa duplikasi | Belum diuji |

Pengujian batas harus mencakup kecepatan tepat 90 km/jam, percepatan tepat 3 m/s², dan pengereman tepat -3,5 m/s². Karena aturan memakai pertidaksamaan ketat, ketiga nilai tersebut tidak memicu event. Episode overspeed selama tiga puluh detik dihitung sebagai satu episode.

## 10 ANALYTICS

Tantangan pertama adalah skor perilaku pengemudi. Rancangan memakai penalti 3 poin per episode harsh braking, 2 per harsh acceleration, dan 1 per overspeed. Bobot ini merupakan keputusan kelompok, bukan angka yang diberikan rubrik. Skor harian dihitung dengan rumus berikut.

Skor = maksimum 0 dan minimum 100 dari nilai 100 - 100 × (3 × N_braking + 2 × N_acceleration + N_overspeed) / jarak_km.

Sebagai contoh hitung, pada jarak 100 km dengan dua braking, satu acceleration, dan tiga overspeed, penalti berjumlah 11 dan skor menjadi 89. Contoh ini bukan hasil eksperimen. Jarak nol menghasilkan skor tidak tersedia. Hari dengan jarak di bawah 10 km tetap ditampilkan, tetapi dikeluarkan dari peringkat utama. Skor tujuh hari memakai total penalti dan total jarak, bukan rata-rata sederhana skor harian.

Tantangan kedua adalah deteksi dugaan kehilangan BBM. Penurunan lebih dari 10% terhadap fuel_l awal dalam interval maksimal lima menit saat kendaraan berhenti memicu alert. Minimal dua sampel valid diperlukan, dengan kecepatan paling tinggi 1 km/jam, perpindahan paling jauh 30 meter, dan gap antarsampel paling lama 10 detik. Penurunan cepat selama berhenti singkat tetap diperiksa. Sensor invalid, pengisian ulang, atau gap besar mereset baseline.

Untuk contoh uji, fuel awal 200 liter yang turun menjadi 179 liter menunjukkan penurunan 10,5% dan harus memicu alert jika syarat berhenti terpenuhi. Turun menjadi 180 liter tepat 10% tidak memicu. Penyebut persentase ditulis pada hasil; mode terhadap kapasitas tangki disediakan jika diminta dosen. Alert menunjukkan dugaan yang perlu diperiksa, bukan bukti pasti pencurian.

Tiga temuan final direncanakan membahas pengemudi terbaik dan terburuk selama tujuh hari, perbandingan efisiensi BBM pada segmen valid, serta dampak gangguan data terhadap analisis. Masing-masing harus memuat angka aktual, rentang tanggal, ukuran sampel, query sumber, dan keterbatasan. Belum ada kesimpulan empiris karena pipeline belum diuji.

## 11 PERFORMANCE MONITORING

Kinerja akan diukur dari throughput kirim dan terima, keterlambatan event, waktu ETL per hari, kecepatan loading, durasi query, ukuran penyimpanan, serta pemakaian sumber daya. Lag dilaporkan dengan median dan persentil ke-95 agar lonjakan tidak tertutup oleh nilai rata-rata. Angka yang dicatat berlaku untuk lingkungan pengujian dan tidak digeneralisasi sebagai kemampuan semua laptop.

Backfill 12.096.000 event dapat memerlukan ruang yang cukup besar setelah overhead indeks dan penyimpanan. Estimasi awal memakai ukuran sampel aktual dikalikan jumlah pesan, lalu diverifikasi saat uji penuh. Bila perangkat terbatas, optimasi dilakukan melalui chunk dan batas resource; mode pratinjau tidak dijadikan bukti pemenuhan skala final.

## 12 VISUALISASI

Dashboard Flask direncanakan menampilkan peta dua puluh truk, status aktif atau stale, agregat satu dan lima belas menit, episode perilaku, alert BBM, konsumsi km/L, serta histori tujuh hari. Peta dan geometri disimpan lokal agar demo tidak bergantung layanan peta berbayar. Waktu pembaruan, satuan, filter, dan status agregat sementara harus terlihat.

Untuk konsumsi km/L, liter pengisian ulang dan episode kehilangan BBM dikeluarkan dari pemakaian perjalanan. Penyebut nol atau negatif ditampilkan sebagai tidak tersedia. Grafik historis harus mengambil hasil warehouse; gambar rancangan pada laporan ini tidak menggantikan screenshot dashboard yang berfungsi.

## 13 KENDALA DAN SOLUSI

Risiko yang telah dikenali pada tahap desain mencakup pertumbuhan volume backfill, ketidaksesuaian versi layanan, duplikasi saat retry, dan perbedaan event time dengan waktu penerimaan. Mitigasinya adalah generator per chunk, penguncian versi setelah smoke test, unique key dan UPSERT, serta batas hari lokal dan toleransi lateness yang eksplisit.

Catatan kendala implementasi akan diisi berdasarkan kejadian nyata dengan format gejala, penyebab, perbaikan, dan bukti uji ulang. Kendala dari contoh praktikum tidak disalin sebagai pengalaman kelompok.

## 14 KESIMPULAN

Rancangan telah menghubungkan kebutuhan domain truk logistik dengan seluruh komponen wajib PID. Spesifikasi menetapkan kontrak pesan, penanganan data kotor, model warehouse, aturan signature, dan uji penerimaan. Tiket membagi tanggung jawab implementasi kepada tiga anggota dengan porsi estimasi setara dan tinjauan silang.

Tahap berikutnya adalah implementasi per tiket, pengujian integrasi, code review, dan retrospektif. Keberhasilan sistem, capaian rubrik, dan temuan berbasis data baru dapat disimpulkan setelah bukti pelaksanaan tersedia. Laporan ini menjadi dasar kerja yang harus diperbarui sebelum pengumpulan final.

## 15 LAMPIRAN

Lampiran kerja meliputi spec.md, tickets/README.md, rencana progres mingguan, manifest simulator, laporan kualitas data, hasil SQL, log pengujian, screenshot dashboard, riwayat commit, dan refleksi individu. Manifest, hasil SQL, log, screenshot, serta refleksi pengalaman belum tersedia pada tahap ini. Video demo maksimal lima menit disimpan di luar GitHub dan URL unlisted dicantumkan setelah video benar-benar tersedia.

Pernyataan penggunaan AI: ChatGPT/Codex membantu telaah persyaratan, penyusunan spesifikasi, pembagian tiket, peninjauan rancangan, dan penulisan dokumen. Anggota kelompok bertanggung jawab memverifikasi rancangan, melaksanakan pengujian, memahami komponen masing-masing, dan melaporkan hasil aktual. Bagian implementasi yang kelak dibantu AI harus ditambahkan pada pernyataan ini.

Rujukan utama adalah README (1).md, RUBRIK.md, TOPIK-4.md, serta PDF DataWarehouse yang disediakan. Dokumentasi teknis pendukung: Apache Spark Structured Streaming, Apache Airflow Dag Runs, dan Eclipse Paho MQTT Python Client. Rujukan teknis lengkap dicatat dalam docs/referensi.md.
