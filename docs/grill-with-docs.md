# Telaah persyaratan dan keputusan desain

## Sumber dan batas tahap
Sumber resmi: README (1).md, RUBRIK.md, TOPIK-4.md. PDF DataWarehouse adalah acuan tampilan laporan, bukan sumber teknologi proyek. Telaah awal menghasilkan spesifikasi dan tiket; setelah itu MVP kode awal ditambahkan. MVP tersebut belum diverifikasi melalui eksperimen atau uji integrasi.

Perintah setup-matt-pocock, /grill-with-docs, /wait-what, /ask-matt, /to-specs, dan /to-tickets tidak ditemukan pada katalog skill sesi. Tidak ada klaim bahwa perintah tersebut telah dijalankan. Telaah berikut menjalankan tujuan perencanaannya secara manual, tanpa mengarang jawaban anggota atau memasang paket yang asalnya tidak diketahui.

## Konflik yang diselesaikan
- Topik: 4B truk logistik sesuai instruksi langsung dan TOPIK-4.md; 5B hanya contoh pada catatan.
- Waktu: 10 minggu adalah materi yang sudah dipelajari. Milestone proyek resmi adalah W1, W3, W5, dan final W6. Tenggat kalender belum diberikan.
- Keterlambatan: rubrik memberikan setengah poin untuk item terlambat yang lolos pada milestone berikutnya; pesan pengguna menyebut lewat tenggat bernilai nol. Tim harus memperlakukan tenggat final sebagai batas keras dan meminta dosen menjelaskan perbedaan ini.
- AI: berkas resmi memperbolehkan dengan pengungkapan. Bahasa tetap formal dan alami; sumber bantuan tidak disembunyikan.
- Sampul: halaman pertama PDF akan dipertahankan sebagai gambar penuh agar identik secara visual; identitas dan judul lama tidak tepat untuk pengumpulan proyek kelompok, sehingga perlu versi identitas kelompok sebelum final.

## Pertanyaan teknis dan jawaban rancangan
1. Apa yang ingin dibuktikan? Data sensor simulasi dapat diintegrasikan, dibersihkan, dianalisis real-time dan historis, serta direproduksi lokal.
2. Bagaimana skala minimum dipenuhi? 20 truk, masing-masing satu pesan per detik saat live dan pada clock simulasi backfill tujuh hari.
3. Apakah backfill sama padat dengan live? Default final satu detik menghasilkan 12.096.000 event sebelum injeksi. Mode ringan 60 detik menghasilkan 201.600 event sebelum injeksi dan hanya dipakai pratinjau. Data dibuat per chunk dan replay historis memakai state terpisah dari live.
4. Apa dasar persentase BBM? Default penurunan relatif terhadap fuel_l awal, bukan kapasitas tangki. Karena topik belum merinci penyebut, sediakan parameter relatif_kapasitas bila dosen meminta; keputusan default dan penyebut ditulis dalam laporan.
5. Apa arti satu event? Satu episode pelanggaran, bukan setiap sampel. Episode berakhir setelah kondisi kembali normal; overspeed berkelanjutan dihitung sekali.
6. Bagaimana pesan terlambat ditangani? Gunakan event time UTC, watermark 120 detik, deduplikasi berdasarkan event_id. Pesan lebih lama dari batas masuk audit late_excluded; batch dapat merekonsiliasi historis.
7. Bagaimana kondisi diam dibuktikan? Minimal dua sampel valid dalam interval lebih dari nol sampai lima menit memiliki speed_kmh <= 1, perpindahan dari titik awal <= 30 meter, dan gap antar-sampel <= 10 detik. Berhenti singkat 30 detik tetap diperiksa tanpa syarat durasi minimum empat menit.
8. Mengapa ambang GPS jump terpisah? Kecepatan implisit > 160 km/jam ditandai sebagai loncatan; overspeed 90-160 km/jam tetap perilaku sah untuk deteksi signature. Nilai di luar domain fisik tidak menjadi pelanggaran pengemudi.
9. Bagaimana skor dihitung? Bobot awal braking 3, acceleration 2, overspeed 1 per episode; skor = clamp(100 - 100 x jumlah penalti / jarak_km, 0, 100). Hari dengan jarak nol bernilai NULL; peringkat hanya untuk hari dengan jarak >= 10 km. Bobot dan batas ini pilihan desain.
10. Bagaimana fairness kontribusi dijaga? Setiap anggota mendapat 30 poin estimasi kerja, komponen utama, tes, dokumentasi, dan review lintas komponen; poin bukan nilai atau jam pasti.

## Hal yang masih perlu jawaban manusia
Nama dan NIM anggota kedua/ketiga, kode kelompok, identitas dosen untuk proyek ini, tenggat kalender, serta perubahan identitas sampul. Penyebut BBM dan kepadatan backfill sudah memiliki default eksplisit dan dapat dibahas kepada dosen. Seluruh asumsi desain dapat ditinjau sebelum implementasi; jangan otomatis menjawab YA untuk pertanyaan yang memerlukan fakta.
