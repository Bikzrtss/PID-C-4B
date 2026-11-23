# Tinjauan hasil perencanaan

Tanggal 23 November 2026. Lingkup tinjauan adalah dokumen rancangan dan kesesuaiannya terhadap sumber resmi. Sejak tinjauan tersebut, MVP kode pipeline telah ditambahkan, tetapi belum dilakukan code review implementasi atau retro pengalaman proyek.

## Perbaikan yang sudah diterapkan
- Backfill final ditetapkan 1 Hz/perangkat selama tujuh hari, bukan mode ringan 60 detik.
- Penyebut BBM default adalah fuel_l awal; mode kapasitas dipisahkan dan harus dilaporkan eksplisit.
- Syarat minimum diam empat menit dihapus agar penurunan cepat pada berhenti singkat tidak terlewat.
- Posisi terkini diperbarui segera, terpisah dari window dan signature yang menunggu pengurutan event time.
- Metadata offset unik mencegah retry penyimpanan raw menggandakan pesan pada offset sama.
- Hari batch ditetapkan 00.00-00.00 Asia/Jakarta meskipun jadwal DAG pukul 01.00.
- Aturan batas chunk, tengah malam, state episode dan pembagian jarak harian ditambahkan.
- Rekonsiliasi DQ dipisahkan per jalur streaming/batch, mencakup raw valid dan malformed.
- Tiket dibagi menjadi 30 poin per anggota, masing-masing empat kepemilikan dan empat review silang.

## Pemeriksaan sebelum penyerahan perencanaan
Periksa seluruh tautan lokal, konsistensi pembagian peran, jumlah tiket, keluasan stack, kelengkapan isi laporan dan tidak adanya hasil uji rekaan. Dokumen Word dirender dan ditinjau sebagai pemeriksaan tata letak; hal tersebut bukan bukti uji sistem PID.

## Tinjauan kode dan retro berikutnya
Setiap PR implementasi mengacu pada tiket, menyertakan cara mengulang uji, expected vs actual, keputusan kontrak dan keterbatasan. Reviewer mencoba uji yang relevan, memeriksa kasus batas dan retry, serta memastikan tidak ada rahasia. Temuan ditutup dengan perubahan atau alasan yang dapat diperiksa.

Retro setelah implementasi mencatat hal yang membantu, hambatan nyata, penyebab, tindakan perbaikan, pemilik dan waktu tindak lanjut. Jangan mengisi pembelajaran atau pengalaman individu sebelum kegiatan terjadi.
