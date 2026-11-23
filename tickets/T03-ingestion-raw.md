# T03 — Bridge MQTT–Kafka dan arsip pesan mentah

**Pemilik:** A (Bimo Satrio) · **Reviewer:** B · **Estimasi:** 8 poin · **Target:** W3 · **Status:** Selesai & Terverifikasi (MQTT QoS 1 manual ack -> Kafka telematics.raw -> MongoDB raw_events & raw_invalid).

**Dependensi:** T01 dan kontrak pesan T02. Acuan: bagian 2 dan 5 [spesifikasi](../spec.md), A03/A09.

## Hasil yang harus diserahkan

Bridge Python MQTT ke topik Kafka `telematics.raw`, consumer arsip Kafka ke MongoDB `raw_events`, koleksi `raw_invalid`, indeks, konfigurasi retry/backpressure, dan tes kegagalan. Raw mempertahankan payload asli serta metadata ingestion; penyimpanan raw tidak menjadi sink analitik terdeduplikasi.

## Pekerjaan

1. Definisikan key Kafka perangkat, metadata ingestion_id, event_id bila dapat dibaca, received_at, topic/partition/offset, serta alasan malformed. Jangan membuang payload rusak tanpa jejak.
2. Gunakan MQTT QoS 1; acknowledgment dilakukan setelah Kafka mengonfirmasi penerimaan sesuai kemampuan library yang dipilih. Dokumentasikan dan uji mekanisme manual acknowledgment tersebut.
3. Batasi antrean in-memory, gunakan retry/backoff, dan tampilkan kegagalan koneksi secara jelas. Saat Kafka gagal, bridge tidak boleh mengakui keberhasilan yang belum terjadi.
4. Consumer menyimpan MongoDB dahulu, baru mengizinkan commit offset. Bedakan replay offset transport dari dua pesan duplikat yang sengaja disisipkan simulator.
5. Tambahkan indeks untuk query event time dan pencarian event_id. Unique key `(topic, partition, offset)` wajib mencegah penggandaan replay offset yang sama pada raw valid maupun invalid; pesan source berbeda dengan event_id sama tetap dapat diaudit.

## Acceptance criteria

- **AC1:** Satu event_id valid dapat ditelusuri pada publish MQTT, Kafka, dan MongoDB, lengkap dengan waktu dan metadata source.
- **AC2:** Payload malformed tetap tersimpan pada `raw_invalid` beserta alasan; kegagalan satu pesan tidak diam-diam mematikan seluruh konsumsi.
- **AC3:** Duplikat injeksi pada offset berbeda terlihat pada raw dengan ingestion_id berbeda; replay offset sama tidak menambah raw. Malformed menyimpan metadata offset yang sama lengkapnya. Sink analitik berikutnya mendapatkan event_id untuk deduplikasi.
- **AC4:** Ketika Kafka atau MongoDB dihentikan pada fixture uji, retry terlihat dan offset/ack tidak maju seolah sink sukses. Setelah pulih, data dapat direkonsiliasi.
- **AC5:** Antrean terbatas dan konsumen tidak menahan seluruh data historis di RAM. Keluaran tidak menyatakan exactly-once end-to-end.

## TDD, bukti, dan serah terima

Tulis tes publisher/consumer dengan kegagalan sink dan fixture invalid sebelum implementasi. Lanjutkan uji broker/database nyata setelah unit terarah. Simpan log yang sudah disaring dari rahasia, query raw, source offset, dan rekonsiliasi jumlah. Reviewer B menguji jalur crash setelah insert sebelum commit offset dan memastikan replay tidak menyamarkan duplikat injeksi. Serahkan kontrak raw kepada T05/T07 dan bukti W3 ke T10.
