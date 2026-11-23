# T06 — Signature perilaku pengemudi dan penurunan BBM

**Pemilik:** B (Rekan 1) · **Reviewer:** A · **Estimasi:** 10 poin · **Target:** W5 · **Status:** Selesai & Terverifikasi (Deteksi harsh braking/accel/overspeed, skor 7 hari, & alert BBM turun >10% saat berhenti).

**Dependensi:** T02, T04, T05. Acuan: bagian 5 [spesifikasi](../spec.md), A06/A07/A08/A09.

## Hasil yang harus diserahkan

Deteksi streaming episode harsh braking, harsh acceleration, overspeed, dan dugaan kehilangan BBM; perhitungan skor dengan kontrak yang sama pada batch; sink event idempoten; fixture normal/positif/negatif; serta catatan definisi ambang. T07 mengarsipkan hasil yang sesuai ke warehouse.

## Pekerjaan

1. Episode dimulai saat accel_ms2 < -3.5, accel_ms2 > 3, atau speed_kmh > 90. Nilai tepat pada ambang tidak memicu. ID episode deterministik memakai kendaraan, jenis, dan waktu awal; rangkaian 30 detik dihitung sekali.
2. Hitung jarak hanya dari titik valid; jangan menjembatani gap >120 detik atau perpindahan trip. Skor harian = clamp(100 − 100 × (3×braking + 2×acceleration + overspeed)/D_km, 0, 100). D=0 menghasilkan NULL; D<10 km dilabeli dan dikeluarkan dari peringkat utama.
3. Skor tujuh hari memakai total penalti dibagi total jarak, bukan rata-rata skor harian. Terapkan assignment pengemudi menurut event time dan hari Asia/Jakarta.
4. Untuk kandidat BBM gunakan minimal dua sampel valid dengan durasi >0 dan <=300 detik; seluruh interval harus speed<=1 km/jam, perpindahan<=30 m dan gap<=10 detik. Berhenti singkat 30 detik tetap harus terdeteksi bila penurunannya >10%; jangan menambah minimum diam 4–5 menit. Tangani refuel, missing, perjalanan operasional baru yang memutus kontinuitas, dan gap dengan reset baseline. Pergantian trip administratif karena tengah malam tidak mereset baseline bila kendaraan dan kondisi berhenti kontinu.
5. Default penurunan BBM adalah (fuel_awal−fuel_akhir)/fuel_awal dengan fuel_awal>0: >10% memicu, tepat 10% tidak. Mode relatif kapasitas tangki tersedia sebagai opsi eksplisit jika diminta dosen; mode yang dipakai tidak boleh berubah di tengah perbandingan. Coalesce kandidat overlap menjadi satu episode; simpan alasan, penyebut dan parameter.
6. Konsumsi km/L mengeluarkan refuel dan episode kehilangan BBM; penyebut nol/negatif menghasilkan NULL beserta jarak/liter pembentuknya.

## Acceptance criteria

- **AC1:** -3.5/3/90 tidak memicu; -3.6/3.1/90.1 memicu jenis yang benar; episode berkelanjutan hanya satu event dan restart tidak menggandakan.
- **AC2:** Fixture skor 100 km dengan penalti diketahui, D=0, D<10, pergantian hari/pengemudi, serta agregat tujuh hari cocok dengan hasil hitung independen.
- **AC3:** Mode default dengan fuel awal 200 L turun 21 L dalam interval diam valid memicu, 20 L tidak; berhenti singkat 30 detik dengan drop 11% terdeteksi. Mode kapasitas dengan tangki 300 L turun 31 L memicu dan 30 L tidak. Sampel bergerak, drift berlebih, missing, refuel, fuel awal nol dan gap besar tidak menghasilkan alert palsu.
- **AC4:** Kedua mode penyebut BBM diuji dan mode terpilih terlihat pada konfigurasi, bukti, warehouse, dan laporan.
- **AC5:** Episode tampak di keluaran streaming dan, setelah T07/T08, tercatat satu kali di warehouse. Dashboard memakai istilah “dugaan penurunan/kehilangan BBM”, bukan kepastian pencurian.
- **AC6:** Chunk/hari membawa konteks minimal lima menit dan state episode aktif sampai selesai. Episode lintas tengah malam tidak terpecah/terduplikasi; tanggal driving memakai awal episode dan alert memakai deteksi pertama. Kandidat provisional dibedakan dari hasil yang sudah disahkan.

## TDD, bukti, dan serah terima

Mulai dengan tabel kasus batas dan expected output yang ditinjau reviewer sebelum detector dibuat. Simpan fixture, hasil aktual, parameter dan ID episode, perbandingan skor manual, serta log pemulihan checkpoint. Reviewer A memeriksa sensor invalid tidak menjadi event perilaku dan ledger tidak dibaca detector. Serahkan kontrak episode/perhitungan ke T07/T09/T11 dan bukti signature ke T10/T12.
