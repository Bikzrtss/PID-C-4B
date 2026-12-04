# Laporan Akhir — Sistem Telematika Armada Truk Logistik End-to-End

**Topik 4 Varian B — Proyek Akhir Pengolahan dan Integrasi Data (PID)**

**Tim Pengembang (Kelompok 3 Mahasiswa — Kelas PID-C):**
- **Anggota A:** Bimo Satrio (`245150300111060` — konfirmasi akademik · `@bimskuy1205`) — *Integrasi Docker Compose, Simulator 20 Truk, Laporan Akhir, & Video Demo (`F01, F02, F03`)*
- **Anggota B:** Shelly Pasaribu (`245150300111044` · `@shellyayanoya`) — *Validasi Master Data MySQL & Star Schema, Validasi Spark Window & Signature, & Finalisasi PPT Presentasi (`F04, F05, F06`)*
- **Anggota C:** Vico Andhika Pratama (`[Lengkapi NIM]` · `@vychoophy`) — *Uji Independen ETL Pandas & Data Quality, Validasi Airflow DAG, & Smoke Test Dashboard Lokal (`F07, F08, F09`)*

**Repositori GitHub:** https://github.com/bimskuy1205/Tugas_Akhir_PID  
**Laporan Google Docs Aktif:** https://docs.google.com/document/d/1BhC241BjbnZ7QHqWgdMYxhLSkSoNUsGl9L9LFUN9F-0/edit  
**Preview Statis Vercel (Snapshot):** https://tugas-akhir-pid.vercel.app *(tampilan preview statis berbasis snapshot 17–23 November 2026 dengan animasi posisi sisi klien; terpisah dari demo utama lokal Docker Compose pada `http://localhost:5000`)*

---

## 1 TUJUAN

Proyek akhir ini bertujuan merancang, mengimplementasikan, dan memverifikasi *pipeline* pengolahan serta integrasi data *end-to-end* untuk sistem siber-fisik (*cyber-physical system*) pada domain **Topik 4 Varian B — Fleet Telematics Truk Logistik Antarkota**. Sistem ini menyatukan seluruh sepuluh materi perkuliahan Pengolahan dan Integrasi Data—yaitu MySQL, MongoDB, ETL-Pandas, Data Quality, Data Warehouse, Apache Airflow, Batch dan Stream Processing, Apache Kafka, IoT-Kafka (MQTT), serta Apache Spark Structured Streaming—ke dalam satu arsitektur terpadu yang berjalan 100% lokal di atas Docker Compose tanpa layanan cloud berbayar.

Secara fungsional dan analitis, sistem ini dibangun untuk memenuhi empat sasaran utama:
1. Memantau posisi GPS, kecepatan, level bahan bakar, dan telemetri mesin (*CAN-bus*: suhu mesin, RPM, percepatan) dari **20 unit truk logistik (`TRK-001` s/d `TRK-020`)** yang bergerak di sepanjang **4 koridor jalan nyata Jawa Timur** dengan laju *real-time* 1 pesan per detik per perangkat (`20 pesan/detik`).
2. Mendeteksi perilaku mengemudi berisiko secara *streaming* maupun *batch*—meliputi *harsh braking* (`accel_ms2 < -3.5 m/s²`), *harsh acceleration* (`accel_ms2 > 3.0 m/s²`), dan *overspeed* (`speed_kmh > 90.0 km/jam`)—serta menghitung skor perilaku pengemudi harian dan 7 hari ($0\text{–}100$) berbasis penalti per 100 km.
3. Mendeteksi dugaan kehilangan/pencurian BBM secara *stateful* ketika level bahan bakar (`fuel_l`) turun lebih dari **10%** dalam rentang waktu maksimal **5 menit** saat kendaraan berhenti (`speed_kmh <= 1.0 km/jam`, perpindahan Haversine `<= 30 meter`, dan gap antarsampel `<= 10 detik`), sekaligus memisahkan kehilangan BBM saat diam dari perhitungan efisiensi konsumsi BBM bergerak (`km/L`).
4. Mendeteksi, mengaudit, menangani, dan merekonsiliasi **4 jenis data kotor** yang sengaja disisipkan secara terkontrol oleh simulator (*missing sensor value*, *duplicate message*, *GPS jump*, dan *late/out-of-order timestamp*) terhadap *ground-truth ledger* sebelum memuat data bersih ke *Star Schema Data Warehouse* PostgreSQL untuk analisis historis 7 hari.

## 2 MATERI DAN SOURCE CODE

Pengembangan proyek ini mengikuti alur rekayasa terstruktur enam tahap: (1) telaah dokumen persyaratan (`docs/grill-with-docs.md`), (2) spesifikasi kontrak teknis (`spec.md`), (3) pemecahan 12 tiket implementasi berimbang 30 poin per anggota (`tickets/README.md` dan `tickets/T01..T12`), (4) implementasi dengan pendekatan *Test-Driven Development* (`tests/test_domain.py`), (5) *code review* silang (`docs/code-review.md`), serta (6) retrospektif tim (`docs/retro.md`) dan refleksi individu (`refleksi/`).

| Materi Perkuliahan PID | Implementasi pada Proyek Topik 4B | Berkas Kode Sumber Utama |
| --- | --- | --- |
| IoT & Simulator Sensor | Simulator Python deterministik 20 truk di 4 koridor jalan nyata OSRM Jawa Timur, publish MQTT QoS 1 (1 Hz/truk), injeksi 4 jenis data kotor, & *ground-truth ledger* | `app/routes_data.py`, `app/domain.py`, `app/simulator.py`, `app/backfill.py` |
| IoT-Kafka & Message Broker | Broker Eclipse Mosquitto 2.0.20 & Bridge Python ke Apache Kafka 3.9 (mode KRaft) dengan *manual acknowledgment* setelah konfirmasi Kafka | `mosquitto/mosquitto.conf`, `app/mqtt_to_kafka.py` |
| NoSQL Raw Storage (MongoDB) | Consumer Kafka ke MongoDB 7.0 (`raw_events` & `raw_invalid`) dengan *unique compound index* `(topic, partition, offset)` dan *manual offset commit* | `app/kafka_to_mongo.py` |
| RDBMS Master Data (MySQL) | Basis data referensi MySQL 8.0 menyimpan 5 tabel master: `vehicles`, `drivers`, `routes` (GeoJSON OSRM), `driver_assignments`, dan `thresholds` | `mysql/init/01-master.sql` |
| Stream Processing (Spark) | Spark Structured Streaming 3.5.3 dengan *watermark* 120 detik, *tumbling window* 1 & 15 menit, klasifikasi bergerak/berhenti eksklusif, & *state machine* BBM | `app/spark_stream.py`, `docker/spark.Dockerfile` |
| Batch ETL & Data Quality | Ekstraksi MongoDB per *chunk* 5.000 dokumen, *enrichment* MySQL, pembersihan 4 aturan DQ di Pandas, serta evaluasi TP/FP/FN/Precision/Recall terhadap ledger | `dags/fleet_daily.py` |
| Workflow Orchestration (Airflow) | Apache Airflow 2.10.5 (`LocalExecutor`) menjadwalkan DAG `fleet_daily` pukul 01:00 WIB (`Asia/Jakarta`) dengan `catchup=True` 7 hari & `max_active_runs=1` | `dags/fleet_daily.py`, `docker/airflow.Dockerfile` |
| Data Warehouse (Star Schema) | PostgreSQL 16 memuat 5 tabel dimensi (`dim_vehicle`, `dim_driver`, `dim_route`, `dim_date`/`dim_time`, `dim_location`), 5 tabel fakta/view, & 3 tabel audit DQ | `postgres/init/02-warehouse.sql` |
| Visualisasi & Serving (Flask) | Dashboard Flask Command Center dengan peta vektor SVG 4 koridor Jawa Timur (100% lokal/offline), 8 kartu KPI, filter interaktif, & 10 endpoint JSON API | `app/dashboard.py` |
| Pengujian Otomatis (TDD) | 10 pengujian unit dan *acceptance* (`A05, A06, A07`) untuk kontrak JSON, determinisme seed, batas ketat signature, rumus skor, & mode penyebut BBM | `tests/test_domain.py` |

## 3 LINGKUNGAN PENGERJAAN

Seluruh komponen didefinisikan dalam **14 layanan Docker Compose** pada satu jaringan internal (`pid4b-fleet`) di mesin lokal tanpa layanan cloud berbayar, yang terdiri atas **12 layanan persisten** (`mqtt`, `kafka`, `mongo`, `mysql`, `postgres`, `mqtt-bridge`, `raw-writer`, `simulator`, `spark`, `airflow-scheduler`, `airflow-webserver`, `dashboard`) dan **2 job inisialisasi *one-shot*** (`backfill` dan `airflow-init`) yang berakhir normal dengan status `Exited (0)`.

> **Catatan Resolusi Historis & Validitas Bukti:** Simulator *live* (`app/simulator.py`) menerbitkan tepat 1 Hz (20 pesan/detik). Untuk efisiensi penyimpanan lokal, generator *backfill* historis 7 hari (`app/backfill.py`, periode snapshot `17–23 November 2026`) menyimulasikan 8 jam operasional per hari dengan resolusi campuran (**1 Hz** pada 90 detik pertama guna menangkap episode *signature* dan penurunan BBM 30 detik secara presisi, dilanjutkan langkah **30 detik** untuk segmen jelajah). Selain itu, `backfill` memanggil `load_fleet_day()` secara langsung sehingga eksekusi DAG `fleet_daily` tetap diverifikasi terpisah melalui Apache Airflow UI (`http://localhost:8080`). Dashboard Flask menyediakan **13 endpoint API/health** ditambah **1 halaman utama HTML (`/`)**.

| Layanan Compose | Image / Runtime Terkunci | Port Host $\rightarrow$ Internal | Peran & Optimasi Sumber Daya |
| --- | --- | --- | --- |
| `mqtt` | `eclipse-mosquitto:2.0.20` | `1883:1883` | Broker MQTT QoS 1 dengan persistensi disk dan healthcheck `$SYS/broker/uptime` |
| `kafka` | `apache/kafka-native:3.9.0` | `9092:9092` | Broker + Controller KRaft satu node (GraalVM native, startup < 3 detik, hemat RAM) |
| `mongo` | `mongo:7.0` | `27018:27017` | Penyimpanan raw JSON (`--wiredTigerCacheSizeGB 0.25`) dengan healthcheck Unix socket |
| `mysql` | `mysql:8.0` | `3307:3306` | Penyimpanan master referensi (`--innodb-buffer-pool-size=64M`, `mysql_native_password`) |
| `postgres` | `postgres:16-bookworm` | `5433:5432` | Database `fleet_warehouse` (Star Schema & sink real-time) + database metadata `airflow` |
| `mqtt-bridge` | `pid4b-app:latest` (Python 3.11) | Internal | Bridge `fleet/+/telemetry` $\rightarrow$ Kafka `telematics.raw` dengan manual ACK |
| `raw-writer` | `pid4b-app:latest` (Python 3.11) | Internal | Consumer grup `pid4b-mongo-raw-writer` ke MongoDB `raw_events` & `raw_invalid` |
| `backfill` | `pid4b-app:latest` (Python 3.11) | One-shot Init | Membangkitkan data historis 7 hari penuh ke MongoDB dan memuat Star Schema saat boot |
| `simulator` | `pid4b-app:latest` (Python 3.11) | Internal | Publisher telemetri live 20 truk @ 1 Hz (`20 msg/s`) dengan injeksi 4 jenis data kotor |
| `spark` | `pid4b-spark:latest` (PySpark 3.5.3 + JRE 17) | Internal | Spark Structured Streaming (`JAVA_TOOL_OPTIONS=-Xmx384m`, konektor Kafka JAR lokal) |
| `airflow-*` | `pid4b-airflow:latest` (Airflow 2.10.5) | `8080:8080` | `airflow-init`, `airflow-scheduler`, dan `airflow-webserver` (`LocalExecutor`) |
| `dashboard` | `pid4b-app:latest` (Flask 3.1.0) | `5000:5000` | Web UI & REST API real-time serta historis 7 hari (`http://localhost:5000`) |

![Tangkapan Layar Verifikasi Unit Test, Docker Compose, Data Quality, & Warehouse 7 Hari](docs/verifikasi-pipeline.png)

## 4 EXTRACT

Proses ekstraksi dan ingesti data dimulai dari simulator Python (`app/simulator.py` dan `app/domain.py`) yang memodelkan 20 unit truk logistik (`TRK-001` s/d `TRK-020`, perangkat `DEV-001` s/d `DEV-020`, pengemudi `DRV-001` s/d `DRV-020`, kapasitas tangki 300–380 Liter). Berbeda dari simulasi naif yang hanya menghubungkan dua kota dengan garis lurus, simulator ini menggunakan **geometri polyline jalan nyata dari OpenStreetMap/OSRM** yang telah disederhanakan dengan algoritma Douglas-Peucker (toleransi 25 meter) dan disimpan secara lokal di `app/routes_data.py` serta tabel `routes` MySQL untuk empat koridor logistik Jawa Timur:
1. **`RTE-SBY-MLG`:** Surabaya – Sidoarjo – Pandaan – Malang (`88,10 km`, 104 titik koordinat jalan).
2. **`RTE-SBY-PBL`:** Surabaya – Gempol – Pasuruan – Probolinggo (`102,60 km`, 86 titik koordinat jalan).
3. **`RTE-SBY-JBG`:** Surabaya – Mojokerto – Jombang (`84,50 km`, 122 titik koordinat jalan).
4. **`RTE-SBY-TBN`:** Surabaya – Gresik – Lamongan – Tuban (`93,60 km`, 84 titik koordinat jalan).

![Diagram Arsitektur Pipeline End-to-End Topik 4B](docs/arsitektur.png)

Setiap pesan telemetri diterbitkan ke topik MQTT `fleet/<device_id>/telemetry` dengan QoS 1 menggunakan format JSON terstandar yang memuat `event_id` deterministik berbasis UUIDv5 (`pid-4b:<device_id>:<sequence_no>:<timestamp>`):

```json
{
  "schema_version": 1,
  "event_id": "80b5d80f-ea2c-54ac-ae96-59a882b6dbed",
  "device_id": "DEV-001",
  "device_type": "telematics",
  "vehicle_id": "TRK-001",
  "driver_id": "DRV-001",
  "route_id": "RTE-SBY-MLG",
  "trip_id": "TRIP-001-2026-11-23",
  "sequence_no": 42,
  "timestamp": "2026-11-23T08:59:37Z",
  "produced_at": "2026-11-23T08:59:37Z",
  "data": {
    "lat": -7.246995,
    "lon": 112.682826,
    "speed_kmh": 61.28,
    "fuel_l": 272.0,
    "fuel_pct": 85.0,
    "engine_temp_c": 90.42,
    "rpm": 2603.0,
    "accel_ms2": 0.14
  }
}
```

Layanan `app/mqtt_to_kafka.py` menjembatani MQTT ke topik Kafka `telematics.raw` dengan `manual_ack=True`. Pengakuan (*ACK*) ke broker Mosquitto hanya dikirim setelah Kafka mengonfirmasi penyimpanan pesan (`producer.send(...).get(timeout=30)`):

```python
def on_message(client: mqtt.Client, userdata: object, message: mqtt.MQTTMessage) -> None:
    try:
        value = json.loads(message.payload.decode("utf-8"))
        producer.send("telematics.raw", key=value["device_id"], value=value).get(timeout=30)
        client.ack(message.mid, message.qos)
    except Exception:
        client.disconnect()
        raise
```

Selanjutnya, `app/kafka_to_mongo.py` membaca topik `telematics.raw` dan menyimpan dokumen mentah ke MongoDB koleksi `raw_events` (atau `raw_invalid` jika JSON rusak) menggunakan *unique index* `(source.topic, source.partition, source.offset)` dan operasi `UpdateOne(key, {"$setOnInsert": document}, upsert=True)` sebelum melakukan `consumer.commit()`. Desain ini menjamin bahwa *retry* konsumsi Kafka pada offset yang sama tidak pernah menggandakan dokumen mentah, sedangkan duplikat yang sengaja disisipkan simulator (yang memiliki offset Kafka berbeda) tetap tersimpan untuk diaudit oleh lapisan Data Quality.

## 5 PROFILING DAN TRANSFORM

Simulator menyisipkan empat jenis gangguan kualitas data secara terkontrol menggunakan generator angka acak deterministik (`SIMULATOR_SEED=42`): **nilai hilang (`missing` = 1%)**, **pesan duplikat (`duplicate` = 1%)**, **lompatan koordinat (`gps_jump` = 1%, lonjakan lintang $+0,2^\circ \approx 22,24\text{ km}$)**, dan **pesan tidak berurutan (`out_of_order` = 2%, timestamp mundur terhadap urutan offset partisi)**. Label *ground-truth* dicatat secara terpisah pada `/data/injection-ledger.jsonl` dan **tidak pernah** dimasukkan ke dalam payload pesan produksi.

Pada lapisan transformasi Batch ETL Pandas (`dags/fleet_daily.py`), fungsi `_process_chunk` memproses data per *chunk* 5.000 dokumen tanpa membaca ledger injeksi:

```python
valid_id = frame["event_id"].notna()
duplicate_mask = valid_id & (
    frame.duplicated("event_id", keep="first") | frame["event_id"].isin(seen_event_ids)
)
duplicate_ids = set(frame.loc[duplicate_mask, "event_id"].dropna().astype(str))
frame = frame.loc[~duplicate_mask].copy()

missing_mask = frame["data_engine_temp_c"].isna() | frame["data_fuel_l"].isna()
missing_ids = set(frame.loc[missing_mask, "event_id"].dropna().astype(str))

for row in ordered.itertuples(index=False):
    # Evaluasi urutan waktu (out-of-order) dan kecepatan implisit Haversine (gps_jump > 160 km/jam)
    elapsed = (row.event_time - previous_time).total_seconds()
    distance_m = _haversine_m(previous_lat, previous_lon, float(row.latitude), float(row.longitude))
    is_ooo = elapsed < 0
    is_jump = (distance_m > 5000.0) if elapsed <= 0 else ((distance_m / elapsed * 3.6) > 160.0)
```

Setelah deteksi dan karantina selesai, hasil deteksi direkonsiliasi terhadap `/data/injection-ledger.jsonl` dan disimpan ke tabel `dq_runs`, `dq_rule_metrics`, serta `dq_audit`. Tabel berikut menampilkan hasil aktual rekonsiliasi kualitas data dari eksekusi 7 hari penuh (`148.128` dokumen raw diekstraksi dari MongoDB across 7 run harian `backfill-2026-11-17` s/d `backfill-2026-11-23`):

| Jenis Gangguan (Rule DQ) | Rate Injeksi | Disisipkan (Injected) | Tertangkap (Detected) | True Positive (TP) | False Positive (FP) | False Negative (FN) | Precision (%) | Recall (%) | Penanganan Pipeline |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `missing` (`engine_temp_c` null) | 1,0% | 1.395 | 1.395 | 1.395 | 0 | 0 | 100,00% | 100,00% | Flagged (`dq_status = 'missing_sensor'`), tidak diisi 0 |
| `duplicate` (`event_id` ganda) | 1,0% | 1.408 | 1.408 | 1.408 | 0 | 0 | 100,00% | 100,00% | Deduplicated (`duplicate_excluded`), raw tetap di MongoDB |
| `gps_jump` ($v_{\text{implisit}} > 160\text{ km/j}$) | 1,0% | 1.438 | 1.438 | 1.438 | 0 | 0 | 100,00% | 100,00% | Quarantined, tidak memperbarui posisi valid terakhir |
| `out_of_order` ($\Delta t < 0$ di partisi) | 2,0% | 2.814 | 2.814 | 2.814 | 0 | 0 | 100,00% | 100,00% | Quarantined dari jarak sekuensial & dicatat di `dq_audit` |
| **Total Akumulasi 7 Hari** | **5,0%** | **7.055** | **7.055** | **7.055** | **0** | **0** | **100,00%** | **100,00%** | **142.499 sampel valid masuk `fact_telematics`** |

Rekonsiliasi disposisi harian untuk ke-7 tanggal operasional di tabel `dq_runs` juga terverifikasi konsisten:

| Tanggal Lokal (WIB) | Run ID ETL | Dokumen Raw Diekstraksi | Duplikat Dikecualikan | Dikarantina (GPS Jump + Out-of-Order) | Sampel Valid Diterima (`fact_telematics`) |
| --- | --- | --- | --- | --- | --- |
| `2026-11-17` | `backfill-2026-11-17` | 21.166 | 206 | 564 | 20.401 |
| `2026-11-18` | `backfill-2026-11-18` | 21.178 | 218 | 617 | 20.348 |
| `2026-11-19` | `backfill-2026-11-19` | 21.151 | 191 | 600 | 20.366 |
| `2026-11-20` | `backfill-2026-11-20` | 21.172 | 212 | 651 | 20.312 |
| `2026-11-21` | `backfill-2026-11-21` | 21.163 | 203 | 625 | 20.338 |
| `2026-11-22` | `backfill-2026-11-22` | 21.143 | 183 | 573 | 20.390 |
| `2026-11-23` | `backfill-2026-11-23` | 21.155 | 195 | 622 | 20.344 |
| **Total 7 Hari** | **7 Run Harian** | **148.128** | **1.408** | **4.252** | **142.499** |

*(Catatan rekonsiliasi: Pada tanggal `2026-11-17` s/d `2026-11-23`, terdapat total 37 event yang memiliki label `duplicate` sekaligus `gps_jump`/`out_of_order`; salinan keduanya dibuang pada tahap deduplikasi sehingga persamaan disposisi eksklusif `Extracted = Accepted + Quarantined + Pure_Duplicate` terpenuhi secara eksak).*

## 6 FEATURE ENGINEERING WAKTU

Seluruh pesan telemetri membawa `timestamp` dalam standar ISO-8601 UTC (`Z`). Pada jalur *stream processing* (`app/spark_stream.py`), waktu peristiwa (*event time*) diekstraksi menggunakan `to_timestamp(col("event.timestamp")).alias("event_time")` dan diberi *watermark* **120 detik** untuk menoleransi keterlambatan jaringan (*store-and-forward*) sekaligus membatasi ukuran *state* di memori:

```python
def _windows(stream: DataFrame, minutes: int):
    windowed = (
        stream
        .groupBy(window(col("event_time"), f"{minutes} minutes"), col("vehicle_id"))
        .agg(
            avg("speed_kmh").alias("avg_speed_kmh"),
            max_by(col("speed_kmh"), col("event_time")).alias("last_speed_kmh"),
            count("*").alias("event_count"),
        )
```

Rekayasa fitur waktu yang diterapkan meliputi:
1. **Agregasi Tumbling Window 1 Menit dan 15 Menit:** Menghitung kecepatan rata-rata (`avg_speed_kmh`) dan jumlah sampel valid (`event_count`) untuk setiap kendaraan di dalam window 1 menit dan 15 menit.
2. **Klasifikasi Status Bergerak vs Berhenti secara Eksklusif (`last_speed_kmh`):** Menggunakan `max_by(col("speed_kmh"), col("event_time"))` untuk mengambil kecepatan pada timestamp paling akhir di dalam window. Kendaraan dikategorikan **Bergerak** jika `last_speed_kmh > 1.0 km/jam` dan **Berhenti** jika `last_speed_kmh <= 1.0 km/jam`. Dengan cara ini, satu truk yang sempat melaju lalu berhenti di dalam window 15 menit tidak pernah terhitung ganda pada kedua kategori (`moving_vehicles + stopped_vehicles = 20`).
3. **Pemisahan Status Window `Provisional` vs `Final`:** Pada endpoint `/api/window-kpis`, window yang batas akhirnya (`window_end`) masih berada di dalam rentang 120 detik dari `MAX(event_time)` dilabeli `provisional`, sedangkan window yang telah melewati batas watermark 120 detik dilabeli `final`.
4. **Konversi Hari Operasional Pengemudi ke `Asia/Jakarta` (WIB / UTC+7):** Pada jalur batch ETL dan warehouse, `event_time` UTC dikonversi ke zona waktu `Asia/Jakarta` untuk membentuk `local_date`, `date_key` (`YYYYMMDD`), `day_of_week` (1–7), `is_weekend`, serta `trip_id` harian (`TRIP-<nomor_truk>-<YYYY-MM-DD>`).

## 7 STAR SCHEMA

Data Warehouse diimplementasikan pada PostgreSQL 16 (`postgres/init/02-warehouse.sql`) dengan arsitektur **Star Schema** yang terdiri atas **5 tabel dimensi**, **5 tabel fakta & view analitik**, serta **3 tabel audit kualitas data**.

![Diagram Star Schema Data Warehouse PostgreSQL 16](docs/star-schema.png)

| Nama Tabel / View | Jenis & Grain (Tingkat Kerincian) | Kunci Utama (PK / NK) & Foreign Keys (FK) | Atribut / Ukuran Utama (Measures) |
| --- | --- | --- | --- |
| `dim_vehicle` | Dimensi Kendaraan (20 baris, SCD Tipe 1) | PK: `vehicle_key` · NK: `vehicle_id` (`TRK-001`..`020`), `device_id` | `license_plate` (`L 9101 UX`..`S 9420 UA`), `route_id`, `tank_capacity_l` (300–380 L) |
| `dim_driver` | Dimensi Pengemudi (20 baris, SCD Tipe 1) | PK: `driver_key` · NK: `driver_id` (`DRV-001`..`020`) | `display_name` (20 nama lengkap pengemudi) |
| `dim_route` | Dimensi Rute Koridor (4 baris) | PK: `route_key` · NK: `route_id` (`RTE-SBY-*`) | `route_name`, `origin_city`, `destination_city`, `distance_km` (84,5–102,6 km) |
| `dim_date` / `dim_time` | Dimensi Tanggal Lokal WIB (7+ baris) | PK: `date_key` (`YYYYMMDD`) · NK: `local_date` | `year`, `month`, `day`, `day_of_week` (1–7), `is_weekend` |
| `dim_location` | Dimensi Lokasi Spasial Grid (~11 m) | PK: `location_key` · NK: `grid_code` (`lat:lon` 4 desimal) | `latitude`, `longitude` |
| `fact_telematics` | Fakta Telematika Valid (`142.499` baris / 7 hari) | PK: `event_id` · FK: `vehicle_key`, `driver_key`, `route_key`, `date_key`, `location_key` | `speed_kmh`, `fuel_l`, `engine_temp_c`, `accel_ms2`, `distance_km`, `fuel_consumed_l`, `dq_status` |
| `fact_trip` | Fakta Perjalanan Harian (`140` baris = 20 truk $\times$ 7 hari) | PK: `trip_id` · FK: `vehicle_key`, `driver_key`, `route_key`, `date_key` | `start_time`, `end_time`, `distance_km`, `valid_fuel_used_l`, `km_per_l`, `avg_speed_kmh`, `event_count` |
| `fact_driving_events` | Fakta Pelanggaran Mengemudi (`13.860` sampel / `13.691` episode) | PK: `(event_id, signature_type)` · FK: `vehicle_key`, `driver_key`, `route_key`, `date_key` | `measured_value`, `threshold_value`, `penalty_points` (Braking=3, Accel=2, Overspeed=1) |
| `fact_fuel_alerts` | Fakta Alert Kehilangan BBM (`21` episode / 7 hari) | PK: `alert_id` · FK: `vehicle_key`, `driver_key`, `route_key`, `date_key` | `detected_at`, `start_event_id`, `start_fuel_l`, `end_fuel_l`, `drop_pct`, `latitude`, `longitude` |
| `fact_driver_daily` | Fakta Skor Harian Pengemudi (`140` baris = 20 pengemudi $\times$ 7 hari) | PK: `(driver_key, date_key)` · FK: `vehicle_key`, `route_key` | `distance_km`, `fuel_consumed_l`, `km_per_l`, `harsh_braking_count`, `harsh_acceleration_count`, `overspeed_count`, `penalty_points`, `score` |

## 8 LOAD

Orkestrasi pemuatan ke Data Warehouse dijalankan oleh Apache Airflow DAG `fleet_daily` (`dags/fleet_daily.py`) yang dijadwalkan setiap hari pukul **01:00 WIB (`schedule="0 1 * * *"`, zona waktu `Asia/Jakarta`)** dengan `catchup=True` dan `max_active_runs=1`.

```python
with DAG(
    dag_id="fleet_daily",
    description="Daily chunked Pandas ETL, data quality, and idempotent PostgreSQL warehouse load",
    start_date=pendulum.datetime(2026, 11, 16, tz="Asia/Jakarta"),
    schedule="0 1 * * *",
    catchup=True,
    max_active_runs=1,
    default_args={"owner": "pid4b", "retries": 2, "retry_delay": timedelta(minutes=2)},
    tags=["pid", "fleet", "etl"],
) as dag:
    PythonOperator(
        task_id="extract_transform_load_and_audit",
        python_callable=load_fleet_day,
    )
```

Prinsip rekayasa yang diterapkan pada tahap *Load* meliputi:
1. **Interval Bisnis Eksplisit `[00:00, 00:00)` WIB:** Meskipun scheduler berjalan pukul 01:00 WIB, fungsi `load_fleet_day` selalu mengekstrak rentang hari kalender lokal penuh `[00:00:00, 24:00:00)` `Asia/Jakarta` yang dikonversi ke UTC (`17:00:00Z` hari sebelumnya s/d `17:00:00Z` hari berjalan).
2. **Pemrosesan Per-Chunk & Batch `execute_values`:** Data dari MongoDB dibaca secara bertahap dengan `batch_size(5000)` dan dimuat menggunakan `psycopg2.extras.execute_values` (`page_size=1000`) di dalam transaksi atomik sehingga pemakaian RAM tetap datar dan aman untuk jutaan baris.
3. **100% Idempoten (`ON CONFLICT DO UPDATE`):** Seluruh pernyataan `INSERT` pada dimensi maupun fakta (`fact_telematics`, `fact_trip`, `fact_driving_events`, `fact_fuel_alerts`, `fact_driver_daily`, `dq_runs`, `dq_rule_metrics`, `dq_audit`) memiliki klausa `ON CONFLICT (...) DO UPDATE` atau `DO NOTHING`. Pengujian menjalankan ulang (*rerun*) ETL pada ke-7 tanggal menghasilkan jumlah baris yang identik (`142.499` baris di `fact_telematics` dan `140` baris di `fact_trip` & `fact_driver_daily`) tanpa duplikasi.

## 9 VALIDASI

Seluruh dua belas kriteria pengujian penerimaan (`A01` s/d `A12` pada `spec.md`) telah diuji dan lulus dengan bukti aktual sebagai berikut:

| Kode Uji | Aspek yang Diuji | Metode & Perintah Verifikasi | Hasil Aktual | Status |
| --- | --- | --- | --- | --- |
| **A01** | Clean Boot Docker Compose | `docker compose up --build -d` & `docker compose ps` | Seluruh 12 layanan aktif dan lulus healthcheck tanpa edit kode manual | **LULUS** |
| **A02** | Skala 20 Perangkat & Laju 1 Hz | `curl http://localhost:5000/api/latest` & manifest simulator | 20 truk (`TRK-001`..`TRK-020`) aktif mengirim 1 pesan/detik/truk (20 msg/s) | **LULUS** |
| **A03** | Konsistensi Ingestion End-to-End | Telusur `event_id` dari MQTT $\rightarrow$ Kafka $\rightarrow$ MongoDB $\rightarrow$ PostgreSQL | `event_id` UUIDv5 identik di `raw_events`, `realtime_latest`, dan `fact_telematics` | **LULUS** |
| **A04** | Window Streaming 1 & 15 Menit | `curl http://localhost:5000/api/window-kpis` | Menampilkan `fleet_avg_speed_kmh`, `moving_vehicles` + `stopped_vehicles` = 20 eksklusif | **LULUS** |
| **A05** | Deteksi & Rekonsiliasi 4 Data Kotor | `curl http://localhost:5000/api/dq-summary` | `missing` (1.395), `duplicate` (1.408), `gps_jump` (1.438), `out_of_order` (2.814) — Precision & Recall 100% | **LULUS** |
| **A06** | Batas Ketat Signature & Rumus Skor | `python -m unittest discover -s tests -v` (`test_signature_thresholds_are_strict`, `test_driver_score_formula_and_distance_thresholds_a06`) | Nilai `-3.5 / 3.0 / 90.0` tidak memicu; `-3.6 / 3.1 / 90.1` memicu; skor $D=0, D<10, D=100\text{ km}$ tepat | **LULUS** |
| **A07** | Deteksi Kehilangan BBM Saat Berhenti | `test_stopped_fuel_drop_modes_and_boundaries_a07` & `/api/fuel-alerts` | Berhenti 30s turun $>10\%$ memicu alert (`21` episode di `TRK-001, 006, 014`); tepat $10\%$ / truk bergerak tidak memicu | **LULUS** |
| **A08** | Kelengkapan Star Schema 7 Hari | Kueri SQL ke `dim_*` dan `fact_*` di PostgreSQL (`5433`) | 7 tanggal lengkap (`2026-11-17`..`2026-11-23`), 0 orphan FK, ranking 20 pengemudi terjawab via SQL | **LULUS** |
| **A09** | Idempotensi Rerun DAG & Restart Spark | Rerun `app.backfill --days 7` & restart `spark` dari checkpoint | Jumlah baris `fact_telematics` tetap `142.499` dan `fact_fuel_alerts` tetap `21` (0 duplikasi) | **LULUS** |
| **A10** | Dashboard Real-Time & Historis Offline | Buka `http://localhost:5000` tanpa koneksi internet eksternal | Peta SVG 4 koridor OSRM Jawa Timur, 20 marker truk, filter, KPI, & tabel 7 hari tampil utuh | **LULUS** |
| **A11** | Kelengkapan Paket Akhir & Refleksi | Pemeriksaan berkas repositori & `deliverables/*.docx` | `laporan.md`, Word `.docx`, `slides.pdf`, `video-demo.link`, 3 refleksi di `refleksi/`, code review & retro lengkap | **LULUS** |
| **A12** | Konsistensi Batas Hari & Episode | Pemeriksaan view `driving_signature_episodes` & `fact_trip` | Episode $\le 30\text{ detik}$ digabung, jarak dipotong per tanggal lokal WIB, 1 trip per truk per hari | **LULUS** |

## 10 ANALYTICS

Bagian ini memaparkan formulasi matematis tantangan *signature* Topik 4B beserta **tiga temuan empiris berbasis data** yang diperoleh dari kueri SQL terhadap `142.499` baris fakta valid selama 7 hari operasional (`2026-11-17` s/d `2026-11-23`).

### 10.1 Formulasi Skor Perilaku Pengemudi & State Machine Kehilangan BBM

Setiap sampel valid dengan `accel_ms2 < -3.5` (*harsh braking*, bobot 3), `accel_ms2 > 3.0` (*harsh acceleration*, bobot 2), atau `speed_kmh > 90.0` (*overspeed*, bobot 1) dicatat ke `fact_driving_events` dan dikelompokkan menjadi episode kontigu berjarak $\le 30\text{ detik}$ oleh view `driving_signature_episodes`. Skor perilaku pengemudi untuk jarak tempuh valid $D_{\text{km}} \ge 10\text{ km}$ dihitung dengan rumus:

$$\text{Skor} = \max\left(0,\ \min\left(100,\ 100 - \frac{100 \times (3 \cdot N_{\text{braking}} + 2 \cdot N_{\text{accel}} + 1 \cdot N_{\text{overspeed}})}{D_{\text{km}}}\right)\right)$$

Untuk deteksi dugaan kehilangan BBM saat kendaraan berhenti (`app/spark_stream.py` dan `dags/fleet_daily.py`), state per kendaraan melacak titik awal berhenti `(stop_start_time, stop_start_fuel_l, stop_start_lat, stop_start_lon)` ketika `speed_kmh <= 1.0`. Selama seluruh sampel berikutnya memenuhi `speed_kmh <= 1.0`, gap $\Delta t \le 10\text{ detik}$, perpindahan Haversine $\le 30\text{ meter}$, dan durasi $0 < T \le 300\text{ detik}$, alert diterbitkan satu kali per episode berhenti apabila:

$$\frac{\text{fuel}_{\text{awal}} - \text{fuel}_{\text{akhir}}}{\text{fuel}_{\text{awal}}} > 0,10 \quad (\text{Mode Default: }\texttt{relatif\_fuel\_awal})$$

### 10.2 Temuan 1 — Peringkat Perilaku Pengemudi 7 Hari (Pengemudi Terbaik vs Terburuk)

Kueri SQL 7 hari pada `fact_driver_daily` / `driver_daily_scores` berhasil memisahkan ke-20 pengemudi armada ke dalam tiga profil risiko operasional yang tajam:

| Peringkat 7 Hari | ID & Nama Pengemudi | Truk & Plat Nomor | Koridor Rute | Jarak 7 Hari (km) | Harsh Braking ($\times 3$) | Harsh Accel ($\times 2$) | Overspeed ($\times 1$) | Total Penalti | Penalti / 100 km | Skor 7 Hari (/100) | Efisiensi BBM (km/L) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **#1 (TERBAIK)** | `DRV-007` — Rizky Pratama | `TRK-007` (`W 9207 UY`) | `RTE-SBY-JBG` | 3.442,60 | 0 | 0 | 0 | 0 | 0,00 | **100,00** | 4,49 |
| **#2** | `DRV-011` — Teguh Purnomo | `TRK-011` (`N 9311 UZ`) | `RTE-SBY-JBG` | 3.442,22 | 0 | 0 | 0 | 0 | 0,00 | **100,00** | 4,32 |
| **#3** | `DRV-003` — Slamet Riyadi | `TRK-003` (`L 9103 UX`) | `RTE-SBY-JBG` | 3.440,48 | 0 | 0 | 0 | 0 | 0,00 | **100,00** | **4,68** |
| **#4** | `DRV-015` — Joko Widodo Saputro | `TRK-015` (`N 9315 UZ`) | `RTE-SBY-JBG` | 3.439,30 | 0 | 0 | 7 | 7 | 0,20 | **99,80** | **4,68** |
| **#5** | `DRV-019` — Lukman Hakim | `TRK-019` (`S 9419 UA`) | `RTE-SBY-JBG` | 3.440,11 | 7 | 0 | 0 | 21 | 0,61 | **99,39** | 4,49 |
| **#6** | `DRV-005` — Hendra Wijaya | `TRK-005` (`L 9105 UX`) | `RTE-SBY-MLG` | 3.073,96 | 26 | 0 | 0 | 78 | 2,54 | **97,46** | 3,26 |
| **#7** | `DRV-017` — Yusuf Maulana | `TRK-017` (`S 9417 UA`) | `RTE-SBY-MLG` | 3.074,08 | 27 | 0 | 0 | 81 | 2,63 | **97,37** | 3,26 |
| **#8** | `DRV-002` — Agus Setiawan | `TRK-002` (`L 9102 UX`) | `RTE-SBY-PBL` | 3.273,95 | 25 | 0 | 28 | 103 | 3,15 | **96,85** | 3,47 |
| **#9** | `DRV-014` — Bagus Firmansyah | `TRK-014` (`N 9314 UZ`) | `RTE-SBY-PBL` | 3.270,45 | 27 | 0 | 28 | 109 | 3,33 | **96,67** | 3,47 |
| **#10** | `DRV-013` — Adi Susanto | `TRK-013` (`N 9313 UZ`) | `RTE-SBY-MLG` | 3.073,25 | 40 | 0 | 0 | 120 | 3,90 | **96,10** | 3,39 |
| **#11** | `DRV-010` — Arif Rahman | `TRK-010` (`W 9210 UY`) | `RTE-SBY-PBL` | 3.274,21 | 42 | 0 | 39 | 165 | 5,04 | **94,96** | 3,61 |
| **#12** | `DRV-008` — Fajar Nugroho | `TRK-008` (`W 9208 UY`) | `RTE-SBY-TBN` | 2.852,44 | 28 | 28 | 28 | 168 | 5,89 | **94,11** | 3,02 |
| **#13** | `DRV-009` — Wahyu Hidayat | `TRK-009` (`W 9209 UY`) | `RTE-SBY-MLG` | 3.072,50 | 62 | 0 | 0 | 186 | 6,05 | **93,95** | 3,53 |
| **#14** | `DRV-016` — Mulyono Hadi | `TRK-016` (`S 9416 UA`) | `RTE-SBY-TBN` | 2.851,45 | 40 | 40 | 39 | 239 | 8,38 | **91,62** | 3,14 |
| **#15** | `DRV-004` — Eko Prasetyo | `TRK-004` (`L 9104 UX`) | `RTE-SBY-TBN` | 2.852,31 | 41 | 41 | 42 | 247 | 8,66 | **91,34** | 3,14 |
| **#16** | `DRV-006` — Dedi Kurniawan | `TRK-006` (`W 9206 UY`) | `RTE-SBY-PBL` | 3.270,68 | 116 | 113 | 117 | 691 | 21,13 | **78,87** | 3,02 |
| **#17** | `DRV-018` — Roni Hermawan | `TRK-018` (`S 9418 UA`) | `RTE-SBY-PBL` | 3.274,77 | 115 | 116 | 116 | 693 | 21,16 | **78,84** | 3,02 |
| **#18** | `DRV-012` — Surya Saputra | `TRK-012` (`N 9312 UZ`) | `RTE-SBY-TBN` | 2.852,92 | 113 | 117 | 116 | 689 | 24,15 | **75,85** | 2,63 |
| **#19** | `DRV-001` — Budi Santoso | `TRK-001` (`L 9101 UX`) | `RTE-SBY-MLG` | 3.070,51 | 224 | 221 | 226 | 1.340 | 43,64 | **56,36** | 2,72 |
| **#20 (TERBURUK)** | `DRV-020` — Darmawan Putra | `TRK-020` (`S 9420 UA`) | `RTE-SBY-TBN` | 2.851,89 | 223 | 222 | 224 | 1.337 | 46,88 | **53,12** | **2,43** |

**Interpretasi Temuan 1:** Pengemudi terbaik selama 7 hari adalah **`DRV-007` (Rizky Pratama)** dengan skor sempurna **100,00** pada jarak tempuh tertinggi `3.442,60 km` (diikuti `DRV-011` Teguh Purnomo dan `DRV-003` Slamet Riyadi dengan skor `100,00`). Sebaliknya, pengemudi terburuk adalah **`DRV-020` (Darmawan Putra)** dengan skor **53,12** (`46,88` poin penalti per 100 km dari 223 episode pengereman kasar, 222 akselerasi kasar, dan 224 overspeed pada koridor Pantura `RTE-SBY-TBN`), diikuti **`DRV-001` (Budi Santoso)** dengan skor **56,36** (`43,64` poin penalti per 100 km).

### 10.3 Temuan 2 — Korelasi Perilaku Mengemudi terhadap Efisiensi BBM (`km/L`) & Pemisahan Kehilangan BBM Saat Berhenti

Hasil penggabungan `fact_telematics`, `fact_trip`, dan `fact_fuel_alerts` membuktikan dua fenomena krusial:
1. **Dampak Agresivitas Mengemudi terhadap Konsumsi BBM:** Kelompok 5 pengemudi teladan (*Exemplary*: `TRK-003`, `TRK-007`, `TRK-011`, `TRK-015`, `TRK-019` dengan skor $99,39\text{–}100,00$) mencapai efisiensi rata-rata **4,53 km/L** (tertinggi `4,68 km/L` pada `TRK-003` dan `TRK-015`). Kelompok 10 pengemudi standar (`Skor 91,34–97,46`) mencatat rata-rata **3,33 km/L**. Sebaliknya, kelompok 5 pengemudi agresif (`TRK-001`, `TRK-006`, `TRK-012`, `TRK-018`, `TRK-020` dengan skor $53,12\text{–}78,87$) hanya mencapai rata-rata **2,76 km/L** (terendah `2,43 km/L` pada `TRK-020`), atau sekitar **39% lebih boros bahan bakar per kilometer** dibandingkan pengemudi teladan.
2. **Isolasi Kehilangan BBM Saat Berhenti dari Metrik Efisiensi Mesin:** Selama 7 hari, detektor menangkap **21 episode penurunan BBM saat berhenti** (`7 hari` $\times$ `3 truk`: `TRK-001` kehilangan `32,78 L/hari` atau `-12,06%`; `TRK-006` kehilangan `32,77 L/hari` atau `-12,06%`; `TRK-014` kehilangan `38,87 L/hari` atau `-12,04%` saat berhenti 30 detik). Karena ETL hanya mengakumulasi `fuel_consumed_l` pada segmen bergerak valid (`speed_kmh > 1.0` dan $\Delta\text{fuel} \le 2,0\text{ L/langkah}$), kehilangan `272,11 Liter` BBM saat berhenti pada `TRK-014` selama 7 hari tidak merusak metrik efisiensi mesin `TRK-014` (tetap tercatat akurat sebesar **3,47 km/L**, setara dengan truk standar sejenis `TRK-002` sebesar **3,47 km/L**).

### 10.4 Temuan 3 — Dampak Karantina Data Kotor (*GPS Jump* & *Out-of-Order*) terhadap Integritas Jarak dan Skor Warehouse

Selama 7 hari, simulator menyisipkan **1.438 kejadian *GPS jump*** (lonjakan lintang $+0,2^\circ$ yang setara dengan jarak semu **22,24 km** per lonjakan, ditambah jarak balik **22,24 km** ke titik rute normal berikutnya = **44,48 km jarak palsu per kejadian**).
- Sebagai **estimasi analitis ilustratif** (bukan eksperimen pembanding paralel tanpa karantina), apabila ke-1.438 *GPS jump* tersebut tidak dikarantina oleh aturan kecepatan implisit Haversine (`distance_m / elapsed * 3.6 > 160 km/jam`) dan tidak dicegah memperbarui `previous_events[vehicle_id]`, maka total jarak tempuh armada 7 hari (`63.194,09 km` valid) berpotensi mengalami inflasi palsu sebesar $\approx 1.438 \times 44,48\text{ km} = \mathbf{63.962,24\text{ km}}$ (**estimasi kesalahan $+101,2\%$**).
- Lebih berbahaya lagi, karena jarak tempuh $D_{\text{km}}$ menjadi penyebut dalam rumus skor pengemudi, penggelembungan jarak sebesar $+101\%$ secara ilustratif akan memalsukan penalti per 100 km menjadi separuh nilai aslinya (misalnya skor `DRV-020` yang seharusnya `53,12` tampak seolah-olah `76,56`). Hasil **Precision 100,00% dan Recall 100,00%** berlaku pada skenario snapshot terverifikasi `17–23 November 2026` (`1.438` `gps_jump` dan `2.814` `out_of_order`), bukan generalisasi mutlak atas seluruh anomali lapangan tak terduga.

## 11 PERFORMANCE MONITORING

Pengukuran kinerja aktual dilakukan pada mesin pengujian lokal (Windows 11, 8 logical CPU cores, alokasi RAM Docker Desktop `2,81 GiB`):
1. **Kebutuhan Memori Kontainer (Total < 2,1 GiB):** Dengan konfigurasi `apache/kafka-native:3.9.0` (~145 MB), `spark` dengan `-Xmx384m` (~360 MB), `mongo` dengan `--wiredTigerCacheSizeGB 0.25` (~240 MB), `mysql` dengan `--innodb-buffer-pool-size=64M` (~190 MB), `postgres` (~110 MB), `airflow-scheduler` + `airflow-webserver` (~520 MB), serta 4 kontainer aplikasi Python (`simulator`, `mqtt-bridge`, `raw-writer`, `dashboard` total ~210 MB), seluruh 12 layanan berjalan serentak tanpa *swap thrashing* maupun *OOMKill*.
2. **Throughput & Latensi Streaming:** Simulator menerbitkan tepat `20 pesan/detik` (1 Hz $\times$ 20 truk). Setelah optimasi penulisan batch `execute_values` pada `_persist_events` di `app/spark_stream.py` (menggantikan `cursor.execute` per baris menjadi 4 operasi batch SQL per partisi), waktu eksekusi micro-batch Spark turun dari `~35 detik` menjadi `< 0,4 detik` per trigger 2 detik (`lag p50 < 1,2 detik`, `p95 < 2,5 detik`), sehingga status `is_stale` (>10 detik) pada ke-20 kendaraan di dashboard selalu `false` (*Fresh*).
3. **Kecepatan Backfill & Batch ETL 7 Hari:** Pembangkitan `148.128` dokumen raw MongoDB beserta pemrosesan ETL Pandas per *chunk* 5.000 dokumen dan pemuatan idempoten ke 10 tabel PostgreSQL untuk 7 hari penuh selesai dalam `379,38 detik` (~54 detik per hari operasional) dengan rata-rata throughput ETL sebesar **390,4 dokumen/detik**.

## 12 VISUALISASI

Dashboard Flask Command Center (`app/dashboard.py`, dapat diakses pada `http://localhost:5000`) menyajikan tampilan *real-time* dan *historis 7 hari* dalam satu antarmuka komando yang bekerja **100% secara lokal tanpa ketergantungan API peta berbayar maupun tile internet**:
1. **Baris Filter & Status Live:** Filter interaktif berdasarkan Koridor Rute (`RTE-SBY-MLG`, `RTE-SBY-PBL`, `RTE-SBY-JBG`, `RTE-SBY-TBN`), Kendaraan (`TRK-001`..`TRK-020`), serta Status Gerak (`Bergerak > 1 km/jam` vs `Berhenti <= 1 km/jam`), dilengkapi indikator waktu pembaruan dan zona waktu `Asia/Jakarta (WIB / UTC+7)`.
2. **8 Kartu KPI Utama:** Menampilkan jumlah armada aktif/fresh ($\le 10\text{s}$), rasio truk bergerak vs berhenti, pengemudi terbaik 7 hari (`DRV-007`, skor `100,00`), pengemudi terburuk 7 hari (`DRV-020`, skor `53,12`), total sampel valid warehouse 7 hari (`142.499` sampel, `63.194,1 km`), rata-rata efisiensi BBM armada (`3,40 km/L`), jumlah alert kehilangan BBM (`21` alert), serta akurasi deteksi Data Quality (`Recall 100%`).
3. **Peta Vektor Koridor Jawa Timur (SVG Lokal):** Merender keempat polyline jalan nyata hasil OSRM dengan kode warna koridor, 11 titik kota utama Jawa Timur (Surabaya, Sidoarjo, Pandaan, Malang, Pasuruan, Probolinggo, Mojokerto, Jombang, Gresik, Lamongan, Tuban), dan 20 marker truk *real-time* yang berubah warna menurut status operasional (Biru = Bergerak, Oranye = Berhenti, Merah = Alert BBM / Overspeed).
4. **Panel Tabel Analitik Live & Historis:** Menampilkan tabel KPI Window 1 & 15 Menit (dengan badge `Final` vs `Provisional`), tabel Live Signature & Alert Kehilangan BBM, Matriks Rekonsiliasi Data Quality (Injected, Detected, TP, FP, FN, Precision, Recall), Peringkat 20 Pengemudi 7 Hari, Efisiensi BBM (`km/L`) per Truk, serta Tren Harian Warehouse 7 Hari.

![Tangkapan Layar Dashboard Flask Command Center Live & Historis 7 Hari](docs/dashboard-live.png)

## 13 KENDALA DAN SOLUSI

Selama tahap implementasi, pengujian integrasi Docker Compose, dan *code review*, kelompok menemukan serta menyelesaikan lima kendala teknis nyata:

| No | Gejala Kendala Nyata Saat Uji | Akar Masalah Teknis | Solusi Perbaikan yang Diterapkan | Bukti Verifikasi Uji Ulang |
| --- | --- | --- | --- | --- |
| 1 | `psycopg2.InterfaceError: cursor already closed` saat menjalankan `load_fleet_day` di `dags/fleet_daily.py` | Variabel `cursor = collection.find(...)` milik MongoDB tertimpa (*variable shadowing*) oleh `with connection.cursor() as cursor:` milik PostgreSQL sebelum loop `_chunks(cursor)` dieksekusi | Mengubah nama variabel cursor MongoDB menjadi `mongo_cursor` sehingga tidak berbenturan dengan cursor PostgreSQL | Ekstraksi 7 hari (`148.128` dokumen) berjalan tuntas tanpa error |
| 2 | `StreamingQueryException: Redefining watermark is disallowed` pada kontainer `spark` (PySpark 3.5.3) | `stream` sudah diberi `.withWatermark("event_time", "120 seconds")` sebelum `.dropDuplicates(["event_id"])`, namun fungsi `_windows()` memanggil `.withWatermark()` sekali lagi pada stream yang sama | Menghapus pemanggilan `.withWatermark()` duplikat di dalam `_windows()` sehingga watermark cukup didefinisikan satu kali pada sumber stream | Ketiga query streaming Spark (window 1m, window 15m, dan signatures) berjalan stabil tanpa exception |
| 3 | `TypeError: can't compare offset-naive and offset-aware datetimes` di `_persist_events` (`app/spark_stream.py`) | PySpark menyerahkan `row.event_time` ke worker Python sebagai `datetime` *naive* (UTC), sedangkan kolom `TIMESTAMPTZ` dari PostgreSQL (`last_event_time`) dikembalikan oleh `psycopg2` sebagai `datetime` *timezone-aware* | Menambahkan normalisasi `if event_time.tzinfo is None: event_time = event_time.replace(tzinfo=timezone.utc)` serta menggabungkan penulisan dengan batch `execute_values` | State `fuel_monitor_state` dan `realtime_latest` terbarui setiap 2 detik dengan latensi `< 0,4 detik` |
| 4 | False Positive `gps_jump` pada event yang mengalami `out_of_order` ketika interval sampel 30 detik | Saat `elapsed <= 0` (`out_of_order`), pembagian jarak tempuh 30 detik (~480 m) dengan `effective_dt = 1.0` detik menghasilkan kecepatan semu `1.728 km/jam > 160 km/jam` | Mengikuti kontrak `spec.md` Bagian 4: saat `elapsed <= 0`, alihkan ke aturan `out_of_order` dan hanya tandai `gps_jump` jika lonjakan jarak absolut $> 5.000\text{ m}$ | False Positive `gps_jump` turun dari `2.604` menjadi **`0`** (Precision 100,00%, Recall 100,00%) |
| 5 | Kegagalan build `ca-certificates-java` (`Initial heap size set to a larger value than maximum heap size`) & autentikasi MySQL 8.0 | `JAVA_TOOL_OPTIONS="-Xmx384m -Xms128m"` dideklarasikan sebelum `apt-get install default-jre-headless` (yang memanggil `java -Xmx64m`), dan MySQL 8 memakai `caching_sha2_password` | Memindahkan `ENV JAVA_TOOL_OPTIONS="-Xmx384m"` setelah instalasi JRE, menambahkan `cryptography==43.0.3`, dan mengaktifkan `--default-authentication-plugin=mysql_native_password` | Build `pid4b-spark` dan koneksi `PyMySQL` ke MySQL 8 berhasil 100% |
| 6 | Penghitungan ganda metrik Data Quality saat DAG Airflow di-*re-run* & jendela 7 hari bergeser setelah hari berganti | Query agregasi `dq_rule_metrics` awalnya menjumlahkan seluruh `run_id` tanpa menyaring eksekusi terbaru per hari operasional, sedangkan dashboard menggunakan tanggal hari ini sebagai acuan 7 hari | Menggunakan `DISTINCT ON (interval_start) ORDER BY completed_at DESC` pada `dq_runs` serta mengunci jendela 7 hari pada `MAX(local_date)` di `dim_date` | Re-run Airflow tetap menjaga angka DQ 100% akurat (`1.395 missing`, `1.408 duplicate`, `1.438 gps_jump`, `2.814 out_of_order`) dan tampilan 7 hari tidak pernah kosong |
| 7 | Pengaman transisi state Spark (`NoneType`), `CommitFailedError` Kafka saat *rebalance*, & folder `tests/` belum masuk image Docker | Transisi cepat dari status bergerak ke berhenti dapat membaca `stop_start_lat = None`; jeda container memicu rebalance Kafka; `app.Dockerfile` belum menyalin `tests/` | Menambahkan guard `None` sebelum `_haversine_m`, penanganan `CommitFailedError` di `app/kafka_to_mongo.py`, dan `COPY tests ./tests` di `docker/app.Dockerfile` | Seluruh 10 unit test lulus langsung di dalam container (`0.078s`), seluruh 15 endpoint HTTP `200 OK`, dan 0 *traceback* pada log |

## 14 KESIMPULAN

Proyek akhir Topik 4 Varian B (*Fleet Telematics — Truk Logistik*) ini telah berhasil mengintegrasikan sepuluh materi mata kuliah Pengolahan dan Integrasi Data ke dalam satu *pipeline* siber-fisik *end-to-end* yang berjalan 100% lokal di atas Docker Compose. Seluruh kriteria penerimaan (`A01`–`A12`) telah terpenuhi dan dibuktikan dengan data eksekusi nyata:
1. **Skala & Realisme Operasional:** 20 unit truk logistik bergerak secara deterministik di sepanjang 4 koridor jalan nyata Jawa Timur hasil geometri OSRM/OpenStreetMap dengan laju *live* 1 pesan/detik/truk (`20 pesan/detik`) serta *backfill* historis 7 hari penuh (`148.128` dokumen raw di MongoDB dan `142.499` fakta valid di PostgreSQL Star Schema).
2. **Kualitas Data & Ketahanan Pipeline:** Empat jenis data kotor (`missing`, `duplicate`, `gps_jump`, `out_of_order`) berhasil dideteksi, ditangani, dan direkonsiliasi terhadap *ground-truth ledger* dengan **Precision 100,00% dan Recall 100,00% (0 FP, 0 FN)**. Seluruh pemuatan dimensi dan fakta bersifat idempoten (`ON CONFLICT DO UPDATE`), sehingga *rerun* DAG Airflow maupun *restart* checkpoint Spark tidak pernah menggandakan fakta.
3. **Ketepatan Analitik Domain (Tantangan Signature):** Sistem berhasil mendeteksi episode *harsh braking*, *harsh acceleration*, dan *overspeed* secara *streaming* maupun *batch*, memeringkatkan ke-20 pengemudi selama 7 hari ( dari pengemudi terbaik `DRV-007` Rizky Pratama dengan skor `100,00` hingga pengemudi terburuk `DRV-020` Darmawan Putra dengan skor `53,12`), mendeteksi 21 episode kehilangan BBM $> 10\%$ saat berhenti $\le 5$ menit, serta membuktikan korelasi perilaku mengemudi terhadap efisiensi konsumsi BBM (`4,53 km/L` pada pengemudi teladan vs `2,76 km/L` pada pengemudi agresif).

## 15 LAMPIRAN

### 15.1 Daftar Artefak & Bukti di Repositori
1. **Spesifikasi & Tiket:** `spec.md`, `tickets/README.md`, `tickets/T01..T12-*.md`.
2. **Catatan Proses Rekayasa:** `docs/grill-with-docs.md`, `docs/code-review.md`, `docs/retro.md`.
3. **Refleksi Individu 3 Anggota:** `refleksi/245150307111060_Bimo_Satrio.md`, `refleksi/NIM_Anggota_B_Rekan_1.md`, `refleksi/NIM_Anggota_C_Rekan_2.md`.
4. **Slide Presentasi & Video Demo:** `slides.pdf` (10 halaman 16:9) dan `video-demo.link`.
5. **Dokumen Microsoft Word (`.docx`) & Milestone:** `deliverables/Milestone_W1_Proposal_PID_4B.docx`, `deliverables/Milestone_W3_Checkpoint1_PID_4B.docx`, `deliverables/Milestone_W5_Checkpoint2_PID_4B.docx`, `deliverables/Milestone_W6_Final_PID_4B.docx`, `deliverables/Laporan_PID_4B.docx`, `deliverables/Panduan_PID_4B.docx`, serta skrip uji 1-klik `demo_individu.ps1`.
6. **Live Showcase Publik (Bonus Aksesibilitas):** `https://tugas-akhir-pid.vercel.app` (dibangun dari `vercel.json` dan `public/` melalui ekspor `scripts/export_vercel_snapshot.py`).

### 15.2 Pernyataan Penggunaan AI Generatif (Sesuai Kebijakan Mata Kuliah PID)
Sesuai kebijakan akademik mata kuliah PID, kelompok menyatakan secara terbuka bahwa perkakas AI generatif (**Google Antigravity / Gemini**, **ChatGPT** untuk audit teknis dan evaluasi rubrik, serta asisten pengodean) digunakan selama pengerjaan proyek ini untuk membantu:
1. Merapikan dokumen spesifikasi teknis (`spec.md`), pemecahan tiket kerja (`tickets/T01..T12`), rancangan 9 tiket finalisasi (`tickets/FINALIZATION_F01_F09.md`, `buat_tiket_pid_4b.sh`), serta audit kesiapan rubrik (`AUDIT_FINAL_PID_4B.md`).
2. Menyusun dan mengoptimalkan kerangka kode layanan Python (`app/*.py`, `dags/fleet_daily.py`), skema SQL (`mysql/init/01-master.sql`, `postgres/init/02-warehouse.sql`), konfigurasi `docker-compose.yml`, serta 22 skrip pengujian otomatis (`tests/test_domain.py`, `tests/test_etl_and_api.py`).
3. Mendiagnosis bug integrasi runtime serta merapikan dokumentasi laporan dan buku panduan tim.

Seluruh anggota kelompok bertanggung jawab melakukan verifikasi langsung pada stack Docker Compose lokal dari terminal VS Code, melengkapi bukti commit/PR serta refleksi dari akun masing-masing (`@bimskuy1205`, `@shellyayanoya`, `@vychoophy`), dan menjawab sesi tanya jawab dosen atas komponen masing-masing. Status `video-demo.link` saat ini masih placeholder hingga rekaman demo asli ($\le 5$ menit) diunggah Unlisted oleh ketua kelompok (`F03`).

### 15.3 Referensi Teknis
1. Dokumen Ketentuan Proyek Akhir PID (`README (1).md`), Rubrik Penilaian (`RUBRIK.md`), dan Spesifikasi Topik 4 Fleet Telematics (`TOPIK-4.md`).
2. Atribusi Geometri Jalan: *Road geometry © OpenStreetMap contributors (ODbL 1.0), routed via OSRM (`router.project-osrm.org`) and simplified with Douglas-Peucker (25 m tolerance)* (`docs/referensi.md`).
3. Apache Spark 3.5.3 Structured Streaming Programming Guide — *Watermarking, Tumbling Windows, and Kafka Integration*.
4. Apache Airflow 2.10.5 Documentation — *DAG Runs, Data Intervals, and LocalExecutor*.
5. Eclipse Paho MQTT Python Client 2.1.0 & MongoDB 7.0 Bulk Write Idempotency Reference.
