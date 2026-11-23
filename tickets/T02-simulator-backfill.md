# T02 — Simulator armada dan backfill terkontrol

**Pemilik:** A (Bimo Satrio) · **Reviewer:** C · **Estimasi:** 9 poin · **Target:** kontrak W1, simulator W3 · **Status:** Selesai & Terverifikasi (20 truk, 4 rute OSRM Jawa Timur, backfill 7 hari & manifest terverifikasi).

**Dependensi:** kontrak master T04; koneksi MQTT T01 untuk integrasi. Acuan: bagian 3–4 [spesifikasi](../spec.md), A02/A03/A05/A06/A07.

## Hasil yang harus diserahkan

Simulator Python buatan kelompok, konfigurasi seed/laju/injeksi, geometri jalan lokal beserta atribusi, master kompatibel, fixture signature, ledger ground truth terpisah, dan manifest backfill. Mendukung 20 perangkat TRK-001–TRK-020, mode live 1 Hz/perangkat, serta tujuh hari historis dengan generator per chunk.

## Pekerjaan

1. Definisikan schema_version, event_id stabil pada retransmisi, sequence_no, waktu UTC, assignment pengemudi dan trip. Payload memuat seluruh sensor pada spesifikasi; fuel_pct konsisten dengan kapasitas tangki. Akhiri trip ketika pengemudi atau hari lokal berganti; simpan konteks kontinuitas jarak untuk pemotongan segmen lintas hari.
2. Gerakkan truk sepanjang polyline jalan nyata yang disimpan lokal, dengan posisi/kecepatan/percepatan konsisten. Jangan memakai lompatan titik atau garis antarkota sebagai jalan nyata.
3. Buat injeksi missing, duplicate, GPS jump, dan out-of-order dengan persentase terpisah dan seed tetap. Ledger memuat event/jenis/parameter gangguan tanpa diteruskan ke detector produksi.
4. Sediakan skenario normal, harsh braking/acceleration, overspeed, berhenti singkat 30 detik dengan penurunan BBM >10%, isi ulang, dan gangguan sensor. Mode pratinjau yang lebih kasar tetap memerlukan fragmen satu detik untuk memeriksa signature; pratinjau bukan bukti skala final.
5. Mode historis final memakai tujuh tanggal lokal lengkap sebelum hari demo, interval satu detik, dan clock simulasi dipercepat. Manifest mencatat jumlah terjadwal, jumlah setelah injeksi, seed, rentang, interval, dan versi generator. Jalur replay historis mempunyai checkpoint/state terpisah dari live agar watermark tidak membuang data masa lalu.

## Acceptance criteria

- **AC1:** Seed dan konfigurasi sama menghasilkan jejak bersih, injeksi, dan ledger yang sama; pengacakan tidak bergantung waktu komputer.
- **AC2:** Uji live 10 menit memperlihatkan 20 ID dan nominal satu pesan per detik per perangkat. Laporkan jumlah aktual terkirim, bukan menganggapnya pasti 12.000.
- **AC3:** Empat gangguan dapat diaktifkan secara independen; duplikat mempertahankan event_id dan missing tidak menyisipkan label ground truth dalam payload.
- **AC4:** Geometri berada pada rute realistis; perubahan posisi sejalan dengan laju gerak dan tidak melompat ketika berbalik arah.
- **AC5:** Backfill final mencakup tujuh hari lengkap pada 1 Hz/perangkat dan dapat dibuat per chunk. Jumlah terjadwal sebelum injeksi adalah 12.096.000 event; jumlah aktual direkonsiliasi dengan manifest. Mode 60 detik menghasilkan rancangan 201.600 event sebelum injeksi dan diberi label pratinjau.
- **AC6:** Fixture batas menyertakan -3.5/-3.6, 3/3.1, 90/90.1; fuel awal 200 L turun 20/21 L untuk mode default; turun 30/31 L pada tangki 300 L untuk opsi kapasitas; berhenti singkat, bergerak, refuel, missing, dan fuel awal nol.
- **AC7:** Fixture chunk/tengah malam, pergantian pengemudi, dan timestamp identik tersedia. Trip berganti sesuai kontrak dan hasil generator tetap deterministik pada batas tersebut.

## TDD, bukti, dan serah terima

Awali dengan tes kontrak payload, reproducibility seed, koordinat, dan nilai batas yang gagal. Simpan contoh payload valid/invalid, konfigurasi, manifest, jumlah injeksi per jenis dan event unik, serta log publish aktual. Reviewer C memeriksa potensi kebocoran ledger ke detector dan backfill yang terlalu kasar untuk signature. Berikan fixture berversi ke T03/T05/T06/T07; jangan mengklaim detector berhasil dari keberhasilan simulator saja.
