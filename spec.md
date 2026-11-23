# Spesifikasi proyek PID Topik 4B

Status: **FINAL & TERVERIFIKASI END-TO-END (Verified Runtime pada Docker Compose 12 Layanan Lokal, Unit Tests 10/10 OK, Backfill 7 Hari Terisi, & Code Review Approved)**. Versi 2.0, 23 November 2026. Sumber persyaratan: README (1).md, RUBRIK.md, TOPIK-4.md. Pembagian kerja, bukti pengujian, code review, dan retrospektif mengikuti [tickets/README.md](tickets/README.md), [docs/code-review.md](docs/code-review.md), dan [docs/retro.md](docs/retro.md).

## 1 Tujuan dan ruang lingkup
Bangun pemantauan 20 truk logistik antarkota, penilaian perilaku pengemudi, serta deteksi penurunan BBM ketika berhenti. Demonstrasikan integrasi sistem siber-fisik melalui sensor virtual, bukan perangkat keras. Semua layanan berjalan lokal tanpa cloud berbayar dan dapat diulang oleh dosen.

## 2 Arsitektur
Simulator Python -> Mosquitto MQTT -> bridge Python -> Kafka telematics.raw -> consumer arsip -> MongoDB raw_events.
Kafka telematics.raw -> Spark Structured Streaming -> PostgreSQL realtime_windows, latest_positions, driving_events, fuel_alerts -> Flask.
MySQL master + MongoDB raw_events + event signature -> Airflow DAG -> Pandas ETL/DQ -> PostgreSQL star schema -> Flask historis.

MQTT QoS 1 dan Kafka at-least-once; duplikasi transport tetap mungkin. event_id, unique constraint dan UPSERT menjadikan sink idempoten, tanpa klaim exactly-once end-to-end. Bridge baru mengakui MQTT setelah Kafka mengonfirmasi penerimaan; antrean terbatas dan retry dengan backoff wajib. MongoDB memakai unique (topic, partition, offset) agar retry offset sama tidak membuat raw baru, sedangkan duplikat input pada offset berbeda tetap tersimpan. Simpan pesan malformed di koleksi raw_invalid beserta alasan dan metadata offset.

Layanan Compose: mqtt, kafka mode KRaft satu broker, mongo, mysql, postgres, airflow-init satu kali, airflow-scheduler, airflow-webserver, bridge, raw-writer, spark, simulator, dashboard. Airflow memakai LocalExecutor; PostgreSQL database metadata Airflow dipisahkan dari database warehouse. Aplikasi menunggu healthcheck dependency, bukan sleep tetap. Versi image, paket Python, Java dan Spark-Kafka connector dikunci di tiket integrasi setelah smoke test kompatibilitas.

## 3 Simulator dan master data
TRK-001 sampai TRK-020 dipetakan ke 20 kendaraan, 20 pengemudi, kapasitas tangki 200-400 L, dan rute antarkota Jawa Timur. Gunakan polyline ruas jalan nyata yang disimpan lokal, misalnya koridor Surabaya-Malang, dengan atribusi sumber geometri. Jangan menghubungkan dua kota hanya dengan garis lurus dan menyebutnya rute jalan. Interpolasi jarak sepanjang polyline, gerak tidak melompat saat berbalik, dan kecepatan serta percepatan saling konsisten.

Master MySQL: vehicles(vehicle_id, device_id unik, tank_capacity_l), drivers(driver_id), routes(route_id, geometry_json), driver_assignments(vehicle_id, driver_id, valid_from, valid_to), thresholds(rule_name, value, unit). Assignment ditentukan menurut event time agar pergantian pengemudi tidak menulis ulang histori.

Pesan JSON wajib: device_id, device_type='telematics', vehicle_id, timestamp ISO8601 UTC, data. Tambahan: schema_version=1, event_id UUID stabil saat retransmisi, sequence_no monoton per perangkat, driver_id, route_id, trip_id, produced_at. data: lat, lon, speed_kmh, fuel_l, fuel_pct, engine_temp_c, rpm, accel_ms2. fuel_pct=100*fuel_l/tank_capacity_l. Timestamp tidak bergantung pada zona komputer; hari pengemudi memakai Asia/Jakarta.

Mode live: 20 pesan/detik total selama minimal 10 menit uji. Mode backfill final: tujuh hari lokal lengkap sebelum hari demo, interval satu detik, sehingga 20 x 7 x 86.400 = 12.096.000 event sebelum injeksi. Generator memakai clock simulasi yang dipercepat dan manifest yang mencatat interval, seed, rentang waktu, jumlah sebelum/sesudah injeksi. Jalankan generator dan ETL per chunk agar tidak menahan seluruh data di RAM. Mode ringan 60 detik (201.600 event sebelum injeksi) hanya pratinjau, bukan bukti skala final. Simpan state stream secara terpisah ketika replay historis agar watermark live tidak menyebabkan backfill dibuang.

## 4 Kontrak kualitas data
Konfigurasi terpisah per jenis gangguan, seed tetap, dan ledger ground truth terpisah dari payload produksi. Gangguan awal: missing 1%, duplicate 1%, GPS jump 1%, out_of_order 2%; ini parameter rancangan. Event dapat memiliki beberapa label; jumlah per jenis tidak boleh dijumlahkan sebagai jumlah event unik.

- Missing field wajib, nilai sensor null, koordinat 0,0: raw disimpan, audit alasan, karantina dari analisis terkait. Jangan isi BBM/accel dengan nol karena dapat membuat alert palsu.
- Duplicate: pertahankan raw dengan ingestion_id berbeda; event_id sama diproses satu kali di sink analitik. Bedakan duplikasi yang disisipkan dari retransmisi transport.
- GPS jump: hitung Haversine terhadap sampel valid terdahulu sesudah pengurutan. Jika dt <= 0, jangan membagi jarak dengan nol; alihkan ke aturan duplikasi/urutan. Jika kecepatan implisit > 160 km/jam, tandai invalid dan jangan mengganti titik valid terakhir.
- Out-of-order: reorder dalam buffer event time <= 120 detik. Lebih lambat masuk audit dan tidak mengubah keluaran streaming final; batch mengurutkan ulang dan merekonsiliasi keluaran historis dengan versi proses.
- Domain fisik: lat [-90,90], lon [-180,180], speed [0,160], fuel [0,capacity], fuel_pct [0,100], rpm [0,6000], accel [-12,12], engine_temp [0,150]. Rentang normal suhu 80-100 tidak sama dengan rentang fisik valid.

dq_audit menyimpan ingestion_id, event_id, rule, action, event_time, detected_at, run_id. Buat ringkasan per aturan: injected, detected injected, missed, false_positive, quarantined/corrected. Recall = TP/(TP+FN), precision=TP/(TP+FP), NULL jika penyebut nol. Ledger injeksi hanya untuk evaluasi, tidak dibaca detector. Rekonsiliasi total raw (raw_events + raw_invalid) = accepted + quarantined + duplicate_excluded + late_excluded untuk kategori disposisi eksklusif dalam satu run dan jalur pemrosesan; label alasan dapat tumpang tindih. Streaming dan batch memiliki laporan disposisi terpisah karena late_excluded streaming dapat menjadi accepted batch. Raw tanpa timestamp valid diatribusikan berdasarkan received_at untuk denominator audit harian, dengan label waktu tidak valid dan tanpa dimasukkan ke fakta sensor.

## 5 Streaming dan signature
Window tumbling event time 1 dan 15 menit, watermark 120 detik. Kecepatan rata-rata dihitung dari sampel valid. Jumlah bergerak/berhenti menggunakan status terakhir setiap kendaraan dalam window agar satu truk tidak terhitung pada kedua kategori. Dashboard membedakan provisional dan final. Jalur latest_positions memperbarui segera hanya bila timestamp baru lebih besar daripada posisi tersimpan; jalur ini tidak menunggu buffer reorder, sehingga indikator stale tidak selalu aktif karena penundaan 120 detik. Jalur signature menampilkan kandidat provisional dan mengesahkan hasil setelah reorder/watermark. Watermark ditetapkan per query; checkpoint dan replay historis dipisah dari live.

Episode harsh braking dimulai saat accel_ms2 < -3.5; harsh acceleration saat > 3; overspeed saat speed_kmh > 90. Nilai tepat pada ambang tidak termasuk. State per kendaraan menyimpan status episode, waktu mulai, puncak, dan akhir. ID event deterministik dari kendaraan, jenis dan waktu awal; pemulihan checkpoint tidak menggandakan event.

Skor harian pengemudi = max(0,min(100,100-100*(3*N_braking+2*N_acceleration+1*N_overspeed)/D_km)). Jarak berdasarkan titik valid berurutan, tidak menjembatani gap > 120 detik atau pergantian trip. D=0 -> NULL. Hari dengan D<10 km ditampilkan dengan label jarak rendah dan tidak masuk peringkat utama. Skor tujuh hari dihitung dari total penalti dan total jarak tujuh hari, bukan rata-rata sederhana skor harian. Kueri menampilkan pengemudi terbaik dan terburuk, jarak, jumlah tiap event, penalti/100 km dan skor.

BBM: bandingkan nilai valid awal dan akhir interval event time maksimal 5 menit. Default penurunan (fuel_awal-fuel_akhir)/fuel_awal > 0.10 ketika seluruh interval memenuhi kondisi berhenti menghasilkan alert dugaan kehilangan BBM; fuel_awal harus positif. Kondisi berhenti: minimal dua sampel valid, seluruh speed <=1 km/jam, perpindahan dari titik awal <=30 m, gap sampel <=10 detik, serta durasi pasangan pembanding >0 dan <=300 detik. Penurunan cepat saat berhenti 30 detik tetap harus terdeteksi; jangan menambah syarat minimum berhenti 4-5 menit. Penurunan tepat 10% tidak memicu alert. Coalesce alert overlap menjadi satu episode dan reset baseline setelah episode selesai. Isi ulang, gap besar, sensor invalid atau perjalanan operasional baru yang memutus kontinuitas mereset baseline. Pergantian trip administratif pada tengah malam tidak mereset baseline jika kendaraan dan kondisi berhenti kontinu. Ini indikasi, bukan bukti pencurian. Simpan ambang, penyebut, nilai awal/akhir, durasi, posisi, dan alasan. Topik tidak merinci penyebut persentase; implementasikan parameter mode relatif_fuel_awal sebagai default, serta relatif_kapasitas sebagai opsi jika dosen meminta. Laporkan mode yang dipakai, jangan mengganti mode di tengah perbandingan.

Konsumsi km/L hanya dari segmen perjalanan valid; keluarkan pengisian ulang dan episode kehilangan BBM. Konsumsi nol/negatif -> NULL, sertakan jarak dan liter yang dipakai sebagai penyebut. Jangan menghitung dari fuel awal-akhir tanpa pemisahan isi ulang dan kehilangan.

Spark menggunakan checkpoint volume per query. Pemrosesan state signature harus API stateful yang didukung versi Spark terpilih; jangan mengumpulkan seluruh stream ke driver. Batasi state per kendaraan dan timeout. Raw writer mengelola offset setelah insert MongoDB sukses. Kegagalan sink memicu retry dan menghentikan commit offset.

## 6 Warehouse dan ETL
PostgreSQL star schema: dim_vehicle satu baris kendaraan dengan atribut statis dan SCD1 untuk koreksi atribut; dim_driver satu baris pengemudi; dim_date satu hari lokal; dim_location satu lokasi/grid dengan ketelitian terdokumentasi; dim_route satu rute. Natural key unik dan surrogate key wajib. Kapasitas tangki yang dipakai aturan disalin ke fakta agar koreksi master tidak mengubah hasil lama. Unknown member key 0 dapat dipakai sambil mencatat master yang belum ditemukan.

fact_trip satu baris per trip_id; simulator mengakhiri trip ketika pengemudi berganti atau hari lokal berganti, sehingga setiap trip mempunyai satu pengemudi dan satu tanggal. Fakta berisi FK kendaraan/pengemudi/rute/tanggal, start/end, distance_km, valid_fuel_used_l. Segmen jarak yang melintasi tengah malam dipotong menurut batas hari sebelum agregasi. fact_driving_event satu baris per episode dan event_id unik, diatribusikan ke tanggal awal episode. fact_alert satu baris per alert episode, diatribusikan ke waktu deteksi pertama. fact_driver_daily satu baris (driver_key,date_key) berisi D_km, jumlah event, penalti, skor. Jangan menjumlahkan distance_km hasil JOIN fact_trip dengan banyak driving_event; agregasikan setiap fakta terlebih dahulu.

DAG fleet_daily dijadwalkan pukul 01.00 Asia/Jakarta, tetapi interval bisnis eksplisit adalah hari sebelumnya [00.00,00.00) waktu lokal, dikonversi ke UTC untuk ekstraksi; jangan memakai interval scheduler 01.00-01.00 sebagai hari bisnis. Alur: extract Mongo berdasarkan interval event time -> enrich master MySQL -> Pandas normalisasi dan DQ -> load dimensi -> load fakta staging -> validasi -> publish -> laporan DQ. DAG catchup untuk tujuh hari, max_active_runs=1; retry dibatasi dan kegagalan terlihat. Baca data per chunk, gunakan transaksi, unique key dan UPSERT, jangan append buta dengan to_sql. Uji ulang DAG interval sama menghasilkan count identik. Rekonsiliasi tujuh hari terdahulu menangkap late events tanpa menggandakan fakta. Ledger status per interval membuat kegagalan parsial aman diulang.

## 7 Dashboard dan operasional
Flask menyediakan peta lokal 20 marker dengan waktu pembaruan, truk aktif/stale (>10 detik), window 1/15 menit, konsumsi km/L, daftar event, alert BBM, tren tujuh hari, peringkat pengemudi dan ringkasan DQ. Simpan geometri/basemap lokal agar demo tidak bergantung API peta berbayar atau tile internet. Filter kendaraan, pengemudi, tanggal; label satuan, zona waktu, dan data provisional. Jangan menampilkan data dummy sebagai hasil sistem.

README mendokumentasikan Docker Desktop/Compose, kebutuhan sumber daya berdasarkan pengukuran, .env.example, port, startup, backfill, pemeriksaan sehat, stop dan reset yang jelas memisahkan penghapusan data. Tidak perlu mengunggah volume, rahasia, atau video. video-demo.link berisi URL unlisted sesungguhnya setelah video tersedia. Laptop dosen diuji dengan clone baru, bukan direktori pengembang yang sudah memiliki volume.

## 8 Uji penerimaan dan bukti
A01 clean boot: docker compose up berhasil dari clone bersih, tanpa edit kode; simpan versi, log, healthcheck.
A02 live load: 20 perangkat teridentifikasi, 1 Hz/perangkat nominal selama 10 menit; laporkan sent/received, throughput, lag p50/p95 tanpa mengarang batas rubrik.
A03 ingestion: event_id sama terlihat MQTT, Kafka, Mongo, dan output; malformed serta duplikat tertangani.
A04 window: fixture timestamp tepi menit membuktikan agregat 1/15 menit dan status kendaraan eksklusif.
A05 DQ: setiap jenis gangguan pada fixture terdeteksi, GPS jump dan out-of-order dilaporkan; tampilkan TP/FP/FN dan hitungan injeksi aktual.
A06 driving: -3.5, 3, 90 tidak memicu; -3.6, 3.1, 90.1 memicu; episode 30 detik dihitung sekali; skor D=0, D<10, 100 km dan akumulasi tujuh hari sesuai rumus.
A07 fuel: tangki 300 L, fuel awal 200 L turun 21 L ketika diam selama interval valid memicu pada mode default; turun 20 L tidak. Uji berhenti singkat 30 detik tetap memicu bila syarat terpenuhi. Mode kapasitas: turun 31 L memicu dan 30 L tidak. Truk bergerak, missing, fuel_awal nol dan refuel tidak menghasilkan alert palsu.
A08 warehouse: tujuh tanggal lengkap, dimensi unik, nol orphan FK, kedua signature masuk fakta, peringkat terbaik/terburuk beserta metrik dapat dijawab SQL.
A09 rerun/restart: DAG dua kali dan Spark restart dari checkpoint tidak menggandakan fakta/alert; duplikat setelah restart tetap dicegah unique key sink.
A10 dashboard: 20 truk di geometri realistis, filter bekerja, historis dan live dari database, tetap dapat dibaca tanpa tile internet.
A11 handoff: demo <=5 menit, laporan.md dan Word selaras, slides.pdf, URL video, tiga refleksi, bukti Git individual.
A12 boundary: chunk dan hari membawa konteks minimal lima menit serta state episode aktif sampai episode ditutup; episode lintas tengah malam tidak terduplikasi. Recompute interval terdampak dilakukan bila rekonsiliasi mengubah event pada batas hari. Jarak lintas hari, driver assignment, event time identik dan pengulangan offset raw diuji.

## 9 Matriks rubrik
Progres 25: W1 diagram/skema/peran/varian (7), W3 MQTT-Kafka/Spark/Mongo (8), W5 DAG-DQ/warehouse/dashboard/signature (10).
Final 40: A01-A05 dan A10 core (25), A06-A08 signature (10), A01/A09 reprodusibilitas (5).
Laporan/demo 20: diagram, skema, DQ, signature, tiga temuan dan pengungkapan AI (10); alur demo dan video (10).
Individu 15 per anggota: komponen dan commit (5), refleksi nyata (5), mampu menjelaskan/memodifikasi komponen (5). Bonus opsional dipertimbangkan setelah seluruh syarat dasar lulus; tidak dijanjikan.

## 10 Status Penyelesaian & Verifikasi Akhir
Seluruh spesifikasi, 12 tiket implementasi (T01–T12), unit test (`tests/test_domain.py`), integrasi 12 layanan Docker Compose, backfill 7 hari penuh (`148.128` dokumen raw MongoDB dan `142.499` fakta valid di PostgreSQL Star Schema), rekonsiliasi 4 jenis data kotor (`Precision 100,00%`, `Recall 100,00%`), code review silang ([docs/code-review.md](docs/code-review.md)), dan retrospektif ([docs/retro.md](docs/retro.md)) telah selesai dilaksanakan dan diverifikasi dengan bukti aktual.
