# T08 — DAG Airflow dan rekonsiliasi historis

**Pemilik:** C (Rekan 2) · **Reviewer:** A · **Estimasi:** 8 poin · **Target:** W5 · **Status:** Selesai & Terverifikasi (DAG fleet_daily jadwal 01:00 WIB, catchup 7 hari, rerun idempoten).

**Dependensi:** T01 dan T07. Acuan: bagian 6 [spesifikasi](../spec.md), A08/A09.

## Hasil yang harus diserahkan

DAG `fleet_daily` terjadwal 01.00 Asia/Jakarta, pengaturan catchup tujuh hari, max_active_runs=1, retry terbatas, ledger status interval, prosedur backfill/rerun, serta bukti task dan data hasilnya. Metadata Airflow menggunakan database yang terpisah dari warehouse.

## Pekerjaan

1. Nyatakan urutan extract → enrich → Pandas DQ → dimensi → staging fakta → validasi → publish → laporan DQ. Gunakan fungsi T07, jangan menyalin logika DQ yang dapat berbeda.
2. Jadwal 01.00 berbeda dari interval bisnis: proses hari sebelumnya [00.00,00.00) Asia/Jakarta, lalu konversi batas ke UTC. Jangan memakai interval scheduler 01.00–01.00 sebagai satu hari pengemudi. Backfill harus memproses tujuh tanggal lokal lengkap, bukan sekadar tujuh trigger dengan data kosong.
3. Simpan status started/validated/published/failed dan run/version per interval. Rerun memakai key bisnis yang sama dan transaksi yang aman.
4. Jadwalkan rekonsiliasi tujuh hari terdahulu untuk late data tanpa membuat fakta ganda. Catat interval yang berubah dan mengapa. Recompute interval terdampak pada batas hari, sertakan konteks >=5 menit serta state episode aktif sesuai T07, dan cegah overlap konteks dihitung dua kali.
5. Tentukan exception sementara yang layak retry dan exception validasi yang memerlukan perbaikan. Kegagalan harus terlihat pada UI/log; jangan menandai task sukses setelah catch exception.
6. Dokumentasikan CLI/UI untuk trigger, melihat log, retry, dan rerun. Hindari memindahkan payload historis besar melalui XCom.

## Acceptance criteria

- **AC1:** DAG dapat dimuat tanpa import error dan jadwal/zone sesuai kontrak. Dependency task mencegah publish sebelum validasi lulus.
- **AC2:** Backfill final 1 Hz/perangkat mengisi tujuh tanggal yang diharapkan pada warehouse; masing-masing dapat dilacak ke manifest, interval bisnis 00.00–00.00 lokal dan run_id. Fixture tepi 23.59.59/00.00.00 membuktikan tidak ada data hilang/ganda akibat jadwal 01.00.
- **AC3:** Dua run interval sama menghasilkan jumlah/key fakta identik; sink tidak bertambah karena append ulang.
- **AC4:** Saat satu task load digagalkan secara terkontrol, run gagal/ulang terlihat; setelah dipulihkan hasil akhir konsisten dan tidak setengah publish.
- **AC5:** Late event pada rentang rekonsiliasi masuk histori sesuai kebijakan dan memperbarui metrik yang tepat tanpa menggandakan episode.

## TDD, bukti, dan serah terima

Awali dengan tes import/struktur DAG, pemetaan interval, dan rerun ETL yang gagal sesuai fungsi yang belum ada. Lanjutkan run Airflow nyata; screenshot “hijau” saja tidak cukup tanpa query warehouse dan run_id. Simpan log, status task, query jumlah sebelum/sesudah rerun, serta kasus kegagalan. Reviewer A mengulang satu interval menggunakan petunjuk tanpa bantuan lisan. Serahkan prosedur kepada T10 dan bukti kepada T11/T12.
