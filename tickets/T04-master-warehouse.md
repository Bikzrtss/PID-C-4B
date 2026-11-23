# T04 — Master MySQL dan star schema PostgreSQL

**Pemilik:** B (Rekan 1) · **Reviewer:** C · **Estimasi:** 7 poin · **Target:** desain W1, migrasi W3 · **Status:** Selesai & Terverifikasi (5 tabel master MySQL & 5 dimensi + 5 tabel fakta/view Star Schema PostgreSQL aktif).

**Dependensi:** tidak ada untuk kontrak; T01 untuk penerapan database. Acuan: bagian 3 dan 6 [spesifikasi](../spec.md), A08/A09.

## Hasil yang harus diserahkan

DDL/migrasi berversi, seed referensi, diagram relasi dan grain, kontrak sink real-time, serta query validasi. MySQL menyimpan vehicles, drivers, routes, driver_assignments dan thresholds. PostgreSQL memuat dim_vehicle, dim_driver, dim_date, dim_location, dim_route serta fact_trip, fact_driving_event, fact_alert, fact_driver_daily.

## Pekerjaan

1. Tentukan natural key unik dan surrogate key; dokumentasikan unknown member 0 jika dipakai. Tetapkan grain fakta sebelum mendesain JOIN. dim_vehicle satu baris kendaraan dengan SCD1 untuk koreksi; kapasitas tangki saat evaluasi disalin ke fakta agar perubahan master tidak mengubah hasil lama.
2. Assignment pengemudi memakai interval valid_from/valid_to dan lookup berdasarkan event time. Cegah dua assignment aktif yang tumpang tindih untuk kendaraan sama.
3. Definisikan unique key fakta: trip_id, event episode ID, alert episode ID, dan pasangan driver_key/date_key. Trip berakhir saat pengemudi/hari lokal berganti; segmen jarak lintas tengah malam dipotong menurut hari. Episode driving diatribusikan ke tanggal awal, alert ke deteksi pertama. Sediakan staging, transaksi publish, serta ledger interval ETL bersama C.
4. Definisikan tabel real-time `latest_positions`, `realtime_windows`, `driving_events`, dan `fuel_alerts` bersama konsumen T05/T06/T09, termasuk provisional/final dan processed_at.
5. Nyatakan satuan, waktu UTC untuk timestamp dan Asia/Jakarta untuk dim_date/hari pengemudi. Dokumen dim_location menjelaskan ketelitian grid atau lokasi dan keterbatasannya.

## Acceptance criteria

- **AC1:** Migrasi dari database kosong dan seed dapat dijalankan ulang tanpa menggandakan master. Ada 20 kendaraan/perangkat dengan kapasitas tangki 200–400 L dan referensi valid.
- **AC2:** Semua fakta memiliki FK, grain, unique key, dan jenis data yang jelas; tes mencoba memasukkan duplikat dan orphan lalu memastikan aturan bekerja.
- **AC3:** Lookup pengemudi sebelum/sesudah pergantian assignment menghasilkan pengemudi yang benar tanpa mengubah histori. Fixture tengah malam membuktikan grain satu trip/satu pengemudi/satu tanggal dan atribusi episode yang benar.
- **AC4:** Skrip validasi dapat melaporkan jumlah orphan, duplikat natural key, rentang tujuh hari, dan kelengkapan fakta setelah T07/T08 mengisi data.
- **AC5:** Contoh query agregasi tidak menggandakan jarak trip akibat JOIN ke banyak event; agregasi dilakukan pada grain masing-masing terlebih dahulu.

## TDD, bukti, dan serah terima

Mulai dengan tes constraint/grain dan fixture assignment yang gagal, lalu buat migrasi. Simpan diagram, data dictionary, hasil migrasi/seed dan query validasi aktual. Bukti “tujuh hari terisi” baru dilengkapi setelah ETL berjalan; DDL tersedia belum membuktikan data tersedia. Reviewer C menguji grain dan rerun seed. Serahkan kontrak ke T02/T05/T06/T07/T09/T11.
