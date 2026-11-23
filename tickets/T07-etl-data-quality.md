# T07 — Pandas ETL, kualitas data, dan load warehouse

**Pemilik:** C (Rekan 2) · **Reviewer:** B · **Estimasi:** 8 poin · **Target:** W5 · **Status:** Selesai & Terverifikasi (Pandas ETL per chunk 5.000 dok, Precision & Recall DQ 100,00%, UPSERT idempoten).

**Dependensi:** T02, T03, T04 dan kontrak signature T06. Acuan: bagian 4 dan 6 [spesifikasi](../spec.md), A05/A08/A09.

## Hasil yang harus diserahkan

Fungsi ETL Pandas per interval/chunk, enrichment MySQL, normalisasi, karantina dan dq_audit, staging/UPSERT dimensi-fakta PostgreSQL, hasil rekonsiliasi, serta evaluator ledger yang terpisah dari detector produksi. Fungsi siap dipanggil DAG T08 dan CLI uji terarah.

## Pekerjaan

1. Extract raw MongoDB berdasarkan interval bisnis hari lokal [00.00,00.00) yang dikonversi ke UTC dan iterasi per chunk. Urutkan sampel per kendaraan/trip; gunakan master assignment sesuai waktu peristiwa. Bawa konteks minimal lima menit pada batas chunk/hari dan state episode aktif sampai ditutup, tanpa memuat konteks tersebut sebagai fakta baru dua kali.
2. Terapkan missing/domain/0,0/GPS jump/duplikat/out-of-order sesuai spesifikasi. Jangan isi accel/fuel hilang dengan nol. Bedakan koreksi yang sah dari karantina.
3. Audit ingestion_id, event_id, aturan, tindakan, event_time, detected_at dan run_id. Buat kategori disposisi eksklusif accepted/quarantined/duplicate_excluded/late_excluded untuk total raw_events + raw_invalid; label alasan boleh tumpang tindih. Laporan disposisi stream dan batch terpisah karena late_excluded streaming dapat menjadi accepted batch.
4. Batch dapat merekonsiliasi late events historis dengan versi proses yang jelas; jangan menyebut late_excluded pada stream sebagai data yang hilang permanen dari batch.
5. Muat dimensi lalu fakta melalui staging dan transaksi; gunakan unique key/UPSERT, bukan append buta. Validasi sebelum publish agar kegagalan sebagian tidak meninggalkan hasil seolah lengkap.
6. Evaluasi ledger setelah deteksi: injected, detected injected, missed, false positive dan tindakan per jenis. Hitung precision/recall dengan NULL ketika penyebut nol; jangan menjumlahkan label tumpang tindih sebagai event unik.

## Acceptance criteria

- **AC1:** Empat jenis gangguan fixture terdeteksi/ditangani sesuai kebijakan; missing tidak membuat alert BBM/harsh palsu. GPS jump tidak mengganti titik valid terakhir.
- **AC2:** Per interval dan jalur pemrosesan, total raw_events + raw_invalid sama dengan jumlah kategori disposisi eksklusif; evaluator melaporkan TP/FP/FN dan injeksi unik serta per jenis secara konsisten. Tidak mencampur disposisi streaming dan batch dalam satu denominator.
- **AC3:** Detector berjalan tanpa akses ledger; tes memverifikasi hasil tidak bergantung label ground truth.
- **AC4:** Rerun interval sama menghasilkan unique count fakta yang identik, tanpa orphan/duplikat, dan hasil skor/episode sesuai kontrak T06.
- **AC5:** Kegagalan load sebelum publish dapat diulang tanpa setengah hasil terbit. Data tujuh hari lengkap diuji setelah backfill T02 dan orkestrasi T08.
- **AC6:** Boundary chunk/tengah malam, assignment, timestamp identik, dan episode aktif menghasilkan hasil sama dengan fixture tidak terpotong. Recompute interval terdampak memperbarui fakta/episode tanpa duplikasi ketika late data mengubah batas hari.

## TDD, bukti, dan serah terima

Tulis fixture kecil dengan expected audit/disposisi/fakta sebelum ETL. Simpan hasil awal gagal, hasil aktual, query constraint dan rerun, penggunaan chunk, serta ringkasan evaluasi dari run nyata. Reviewer B memeriksa grain, join yang dapat menggandakan jarak, dan kesetaraan formula batch/streaming. Serahkan interface fungsi, exception/retry yang aman, serta ledger interval ke T08; serahkan metrik ke T09/T11.
