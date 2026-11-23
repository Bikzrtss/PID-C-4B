# Referensi dan dasar keputusan

## Ketentuan penilaian
- [README sumber](../README%20%281%29.md): stack, skala, milestone, berkas pengumpulan, kebijakan AI.
- [Rubrik](../RUBRIK.md): bobot 25/40/20/15 dan bonus.
- [Topik 4](../TOPIK-4.md): Varian B, signature, KPI dan kriteria penerimaan.
- [Contoh laporan](../245150307111060_Bimo%20Satrio_DataWarehouse.pdf): susunan 15 bagian dan sampul; bukan sumber hasil proyek.

## Dokumentasi teknis primer
- [Apache Spark Structured Streaming Programming Guide](https://spark.apache.org/docs/latest/streaming/apis-on-dataframes-and-datasets.html): event time, watermark, checkpoint, serta foreachBatch dan deduplikasi sink. Versi dokumentasi harus disesuaikan kembali ketika image dikunci.
- [Apache Airflow Dag Runs](https://airflow.apache.org/docs/apache-airflow/stable/dag-run.html): data interval dan catchup. Jadwal pukul 01.00 bukan otomatis hari kalender lokal.
- [Eclipse Paho MQTT Python client](https://eclipse.dev/paho/files/paho.mqtt.python/html/client.html): manual_ack dan ack() untuk menunda pengakuan sampai proses aplikasi selesai.
- [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) dan [OSRM demo routing service](https://router.project-osrm.org/): sumber geometri polyline jalan Surabaya–Malang yang disimpan lokal di kode simulator dan seed MySQL. Rute yang diambil sebagai geometri tersederhana ini untuk simulasi, bukan navigasi atau klaim posisi jalan presisi. Data OpenStreetMap berada di bawah ODbL; cantumkan atribusi OpenStreetMap saat menampilkan peta/rute.

Geometri rute disimpan lokal sehingga startup tidak memerlukan layanan routing eksternal. Bobot penalti 3/2/1, batas jarak 10 km, toleransi lateness 120 detik, GPS jump 160 km/jam, dan berhenti <=1 km/jam merupakan keputusan desain kelompok, bukan kutipan rubrik; wajib diuji serta dijelaskan.
