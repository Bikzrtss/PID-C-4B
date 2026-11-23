# T11 — Analisis tujuh hari dan tiga temuan berbasis data

**Pemilik:** B (Rekan 1) · **Reviewer:** C · **Estimasi:** 5 poin · **Target:** awal W5, final W6 · **Status:** Selesai & Terverifikasi (SQL 7 hari & 3 temuan empiris berbasis 142.499 fakta valid).

**Dependensi:** T06/T07/T08 dan run tervalidasi T10. Acuan: bagian 5–6 dan 8 [spesifikasi](../spec.md), A08/A11.

## Hasil yang harus diserahkan

Kueri SQL analitik yang dapat diulang, tabel/visual dari run aktual, penelusuran angka ke sumber, tiga temuan dengan keterbatasan, dan bahan bab hasil. Temuan tidak boleh ditulis sebagai hasil eksperimen sebelum data dihasilkan dan diverifikasi.

## Pekerjaan

1. Buat kueri terbaik/terburuk pengemudi selama tujuh hari dengan jarak, N_braking, N_acceleration, N_overspeed, penalti/100 km, dan skor. Jelaskan eligibility jarak rendah dan D=0.
2. Gunakan fixture untuk expected ranking/skor; agregasikan tiap fakta sebelum JOIN agar jarak tidak terlipat. Tetapkan urutan tie-break deterministik yang terdokumentasi tanpa mengubah skor.
3. Pilih tiga pertanyaan awal: dampak gangguan terhadap data layak analisis; hubungan komposisi episode dengan skor pengemudi; ketepatan alert BBM pada skenario diam dibanding skenario negatif. Pertanyaan ini boleh berubah mengikuti data dan bukan kesimpulan yang dijanjikan.
4. Untuk setiap temuan, simpan pertanyaan, run/seed/rentang, query, pembilang/penyebut, tabel hasil, interpretasi, dan keterbatasan simulator. Bandingkan prediksi ground truth dengan deteksi setelah detector berjalan.
5. Jika suatu skenario tidak menghasilkan kejadian, nyatakan jumlah nol aktual dan perbaiki eksperimen secara tercatat bila perlu; jangan menciptakan contoh seolah hasil run.

## Acceptance criteria

- **AC1:** Hasil tujuh hari berasal dari tujuh tanggal lengkap dan query ranking menjawab terbaik serta terburuk beserta metriknya.
- **AC2:** Fixture independen membuktikan skor, tie-break, eligibility, dan pencegahan fan-out JOIN; reviewer dapat mengulang hasil dari database yang sama.
- **AC3:** Tiga temuan mempunyai bukti dan interpretasi yang memisahkan pengamatan dari dugaan sebab. Angka di tabel, narasi, dashboard dan bahan demo konsisten.
- **AC4:** Ringkasan DQ menyebut disisipkan vs tertangkap, TP/FP/FN, tindakan dan jumlah unik, termasuk GPS jump serta out-of-order.
- **AC5:** Tidak ada klaim operasional dunia nyata atau kepastian pencurian yang ditarik hanya dari simulator. Bantuan AI dalam penulisan/analisis dicatat sesuai penggunaan nyata.

## TDD, bukti, dan serah terima

Mulai dengan expected result kueri pada fixture kecil, jalankan gagal, lalu buat kueri. Simpan SQL, output run, definisi metrik, dan cek silang satu pengemudi/alert secara manual. Reviewer C menelusuri tiga temuan ke query dan mendeteksi angka tanpa sumber. Serahkan naskah hasil dan aset asli kepada T12; A dan C tetap menyumbang penjelasan komponen masing-masing.
