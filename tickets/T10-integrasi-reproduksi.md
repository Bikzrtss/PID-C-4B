# T10 — Integrasi, kegagalan, dan reproduksi dari clone bersih

**Pemilik:** A (Bimo Satrio) · **Reviewer:** C · **Estimasi:** 6 poin · **Target:** awal W5, final W6 · **Status:** Selesai & Terverifikasi (Integrasi 12 layanan, A01-A12 lulus, rerun & restart idempoten).

**Dependensi:** sambungan diuji segera tersedia; penerimaan akhir memerlukan T01–T09. Acuan: bagian 8 [spesifikasi](../spec.md), A01–A10 dan A12; A11 dikoordinasikan T12.

## Hasil yang harus diserahkan

Checklist penerimaan dengan status aktual, prosedur run ulang, paket bukti lintas layanan, pengukuran live, uji rerun/restart, dan catatan clone baru. Pekerjaan ini mengintegrasikan tes komponen yang sudah ada, bukan mengganti tanggung jawab uji tiap pemilik.

## Pekerjaan

1. Tulis skenario end-to-end pertama yang gagal karena sambungan belum tersedia; setelah tiap komponen siap, jalankan pada 20 perangkat dan lacak satu event_id dari MQTT hingga dashboard/warehouse.
2. Ukur uji live minimal 10 menit: sent/received per tahap, throughput, backlog/lag p50/p95, timestamp clock, serta aturan perlakuan duplikat. Jangan mengarang batas performa rubrik yang tidak diberikan.
3. Ulang DAG interval sama dan restart Spark dari checkpoint. Lakukan gangguan sink secara terkontrol; buktikan offset/ack serta unique key mencegah kehilangan terselubung atau penggandaan fakta.
4. Uji clone baru pada direktori/lingkungan bersih tanpa volume pengembang. Ikuti README tanpa edit kode. Jika mesin dosen belum tersedia, tulis “uji clone bersih di mesin kelompok” dengan spesifikasi, bukan “lulus di komputer dosen”.
5. Verifikasi konfigurasi contoh, layanan, backfill final 1 Hz/perangkat tujuh tanggal, DQ, signature, peta offline, filter, serta bahan penyerahan. Uji boundary chunk/tengah malam dengan konteks >=5 menit/state episode, timestamp identik, assignment dan replay offset raw. Semua kegagalan yang tersisa menjadi issue dengan pemilik.
6. Audit Git tracked files untuk rahasia, volume, venv, dan video. Ukur kebutuhan sumber daya dari run aktual untuk README.

## Acceptance criteria

- **AC1:** A01–A10 serta A12 pada spesifikasi punya hasil pass/fail/not-run dan bukti/run_id; tidak ada kolom lulus yang hanya disimpulkan dari keberadaan kode. A11 diperiksa bersama T12.
- **AC2:** Clone bersih dapat menjalankan sistem melalui perintah terdokumentasi; catatan mencantumkan mesin dan keterbatasan pengujian.
- **AC3:** Source count, raw count, disposisi DQ, fakta, episode, dan dashboard dapat direkonsiliasi pada fixture dan rentang run yang sama.
- **AC4:** Restart/rerun tidak menggandakan fakta/alert/window sesuai kontrak. Jalur gagal terlihat, dapat dipulihkan, dan ditunjukkan reviewer.
- **AC5:** Uji live melaporkan hasil aktual 20 perangkat beserta metrik yang definisinya jelas; kendala RAM, disk, dan latensi dicatat apa adanya.

## TDD, bukti, dan serah terima

Simpan perintah, commit SHA, versi image/paket, mesin, seed, rentang data, log awal gagal dan hasil ulang, query kontrol, serta ringkasan kondisi belum diuji. Reviewer C menjalankan petunjuk secara independen dan mencatat selisih. Jika ada kegagalan, kembalikan ke pemilik komponen, uji ulang hanya bagian terkait dan regresi penting. Serahkan run yang dibekukan untuk analisis T11 dan demo T12.
