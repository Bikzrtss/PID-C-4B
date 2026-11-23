# T05 — Spark window dan posisi terkini

**Pemilik:** B (Rekan 1) · **Reviewer:** A · **Estimasi:** 8 poin · **Target:** W3 · **Status:** Selesai & Terverifikasi (Watermark 120s, window tumbling 1 & 15 menit, status bergerak/berhenti eksklusif).

**Dependensi:** T01, T03, T04 serta fixture T02. Acuan: bagian 4–5 [spesifikasi](../spec.md), A04/A05/A09.

## Hasil yang harus diserahkan

Job Spark Structured Streaming dari Kafka, normalisasi dan validasi dasar, agregat tumbling 1/15 menit, posisi valid terakhir, audit streaming, sink PostgreSQL idempoten, serta checkpoint persisten per query. Kontrak state per kendaraan dapat digunakan T06.

## Pekerjaan

1. Gunakan event time UTC dengan watermark 120 detik. Deduplikasi event_id dan definisikan penanganan event yang lebih lambat daripada batas final.
2. Terapkan validasi domain, missing/0,0, dan GPS jump terhadap titik valid terdahulu setelah urutan benar. Jika dt <= 0, jangan membagi dengan nol; titik GPS invalid tidak mengganti titik valid terakhir.
3. Hitung kecepatan rata-rata sampel valid. Hitung kendaraan bergerak/berhenti dari status terakhir tiap kendaraan dalam window sehingga kategori eksklusif.
4. Simpan awal/akhir window, jumlah sampel/kendaraan, status final/provisional, serta pembaruan terakhir. Jalur latest_positions memperbarui segera hanya jika timestamp lebih besar dari yang tersimpan, tanpa menunggu reorder 120 detik; jalur window final menunggu watermark. Posisi dashboard tidak boleh mundur akibat pesan terlambat.
5. Gunakan API streaming/stateful yang didukung versi terpilih. Jangan collect seluruh stream ke driver. Batasi state per kendaraan dan dokumentasikan timeout serta checkpoint per query. Pisahkan checkpoint/state replay historis dari live; kandidat signature provisional dan pengesahan sesudah reorder diteruskan kepada T06.

## Acceptance criteria

- **AC1:** Fixture pada batas menit dan 15 menit menghasilkan window yang benar, termasuk timestamp tepat pada tepi kanan yang masuk window berikutnya.
- **AC2:** Satu kendaraan dengan sampel bergerak lalu berhenti dalam window hanya terhitung dalam kategori status terakhir; jumlah kategori tidak melebihi kendaraan unik.
- **AC3:** Fixture out-of-order di dalam 120 detik ditangani sesuai kontrak; late event di luar batas diaudit dan tidak mengubah output streaming final.
- **AC4:** GPS jump dan dt <= 0 tidak menghasilkan kecepatan tak terhingga atau merusak posisi valid berikutnya. Koordinat invalid tidak menjadi marker peta.
- **AC5:** Restart dari checkpoint dan ulang batch sink tidak menggandakan window/posisi. Kegagalan sink tidak ditulis sebagai keberhasilan. Replay historis tidak merusak watermark/state live.
- **AC6:** Posisi terbaru tampil tanpa tertahan watermark; timestamp lebih tua/identik tidak memundurkan marker. Kebijakan timestamp identik deterministik dan diuji bersama urutan/duplikat.

## TDD, bukti, dan serah terima

Tulis fixture timestamp dan expected result sebelum job. Uji terarah lalu jalankan Kafka→Spark→PostgreSQL nyata untuk bukti W3. Simpan input/expected/actual, checkpoint yang dipakai, output window, jumlah late/GPS jump, dan log restart. Reviewer A memeriksa duplicate delivery serta sumber event time. Serahkan keluaran state valid kepada T06, kontrak tabel kepada T09, dan log kepada T10.
