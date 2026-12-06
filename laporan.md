# LAPORAN AKHIR PROYEK PENGOLAHAN DAN INTEGRASI DATA
## Pipeline Siber-Fisik End-to-End Sistem Telematika Armada Truk Logistik (Topik 4 Varian B)

- **Mata Kuliah / Kelas:** Pengolahan dan Integrasi Data (PID) — Kelas `PID-C`
- **Dosen Pengampu:** Achmad Basuki, S.T., M.MG., Ph.D.
- **Institusi:** Program Studi Teknik Komputer, Fakultas Ilmu Komputer, Universitas Brawijaya (Tahun 2026)
- **Repositori GitHub:** https://github.com/Bikzrtss/PID-C-4B
- **Versi Google Docs (Identik):** https://docs.google.com/document/d/1mz7Iasov4eKXpqwRDXq1nRCM-D9zu1yVoeIdOegcLec/edit?usp=drivesdk
- **Presentasi Final (Canva / `slides.pdf`):** https://canva.link/wk9frjholfaf3w2
- **Video Demonstrasi ($\le 5$ menit · Publik):** https://drive.google.com/file/d/1uF2jUKDETWyOP1cbROQBGJbZTCF2GT4w/view?usp=sharing
- **Live Preview Dashboard (Vercel):** https://tugas-akhir-pid.vercel.app

### Disusun Oleh

| No | Nama Lengkap | NIM | Akun GitHub | Tiket & Fokus Kontribusi |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **Bimo Satrio** | `245150307111060` | `@Bikzrtss` | `F01, F02, F09` — Infrastruktur Docker Compose (14 layanan), Simulator 20 truk, MQTT–Kafka–MongoDB, Laporan Akhir, Dashboard Flask (13 API), & 22 Pengujian Otomatis |
| 2 | **Shelly Pasaribu** | `245150300111044` | `@shellyayanoya` | `F04, F05, F06` — Master Data MySQL, Star Schema PostgreSQL, Spark Streaming (Window 1m/15m, Signatures, 21 Alert BBM), & Slide Presentasi |
| 3 | **Vico Andhika Pratama** | `245150307111034` | `@vychoophy` | `F03, F07, F08` — Batch ETL Pandas & 4 Aturan Data Quality (100%), Airflow DAG `fleet_daily`, serta Rekaman Video Demo & `video-demo.link` |

---

## 1. Pendahuluan dan Tujuan

### 1.1 Latar Belakang dan Konteks Sistem Siber-Fisik
Operasional transportasi logistik antarkota menghasilkan aliran data telemetri berfrekuensi tinggi secara kontinu dari sensor posisi global (GPS), sensor level bahan bakar, serta jaringan kontroler mesin kendaraan (CAN-bus). Dalam praktiknya, pengelolaan armada tidak cukup hanya mengandalkan penyimpanan basis data transaksional tunggal, sebab perusahaan ekspedisi memerlukan dua paradigma pengolahan data yang berjalan berdampingan:

1. **Jalur Pemrosesan Aliran Seketika (*Stream Processing*):** memantau posisi truk secara *real-time*, menangkap perilaku mengemudi berisiko (*harsh braking*, *harsh acceleration*, *overspeed*), serta memberikan peringatan dini apabila terjadi penurunan bahan bakar yang tidak wajar saat kendaraan berhenti.
2. **Jalur Pemrosesan Berkala (*Batch Processing*):** membersihkan gangguan kualitas data sensor, memperkaya catatan telemetri dengan data induk perusahaan, serta memuatnya ke dalam gudang data (*data warehouse*) guna mendukung analisis kinerja historis selama tujuh hari operasional.

Proyek akhir mata kuliah Pengolahan dan Integrasi Data (PID) ini mengimplementasikan arsitektur siber-fisik *end-to-end* pada **Topik 4 Varian B (*Fleet Telematics: Truk Logistik*)** yang menyatukan seluruh sepuluh materi perkuliahan—meliputi MySQL, MongoDB, ETL-Pandas, Data Quality, Data Warehouse, Apache Airflow, Batch dan Stream Processing, Apache Kafka, IoT-Kafka (MQTT), serta Apache Spark Structured Streaming—ke dalam satu lingkungan eksekusi lokal berbasis Docker Compose tanpa layanan cloud berbayar.

### 1.2 Tujuan Spesifik dan Ruang Lingkup Implementasi
1. **Simulasi Telemetri Skala Operasional:** Membangun simulator Python deterministik yang menggerakkan **20 unit truk logistik (`TRK-001` hingga `TRK-020`)** di sepanjang empat koridor jalan nyata Jawa Timur berbasis geometri OpenStreetMap/OSRM dengan laju pengiriman **1 pesan per detik per perangkat (20 pesan/detik)** serta pembangkitan data historis *backfill* selama **7 hari penuh**.
2. **Jaminan Integritas Ingesti dan Pemrosesan Streaming:** Menghubungkan broker MQTT (Eclipse Mosquitto) ke Apache Kafka (mode KRaft) menggunakan mekanisme *manual acknowledgment*, mengarsipkan seluruh pesan mentah ke MongoDB secara idempoten, dan menghitung agregasi jendela waktu (*tumbling window* 1 menit dan 15 menit) dengan *watermark* 120 detik pada Apache Spark.
3. **Audit dan Rekonsiliasi Empat Jenis Data Kotor:** Menyisipkan empat jenis gangguan secara terkontrol (`missing`, `duplicate`, `gps_jump`, dan `out_of_order`) yang dicatat pada *ledger* terpisah, kemudian mendeteksi, menangani, serta mengukur akurasi (TP, FP, FN, Precision, Recall) melalui pipeline batch ETL Pandas yang dijadwalkan Apache Airflow.
4. **Implementasi Tantangan Signature dan Analitik 7 Hari:** Mendeteksi peristiwa *harsh braking* (`< -3,5 m/s²`), *harsh acceleration* (`> 3,0 m/s²`), *overspeed* (`> 90,0 km/jam`), menghitung skor perilaku pengemudi harian serta 7 hari (skala `0–100`), mendeteksi dugaan kehilangan BBM (`> 10%` dalam `<= 5 menit` saat berhenti), serta menyajikan visualisasi *real-time* dan historis pada Dashboard Flask yang mudah direproduksi di komputer dosen.

### 1.3 Pemetaan Sepuluh Materi PID terhadap Komponen Kode Sumber

| Materi Perkuliahan PID | Implementasi Teknis pada Topik 4B | Berkas Kode Sumber |
| :--- | :--- | :--- |
| **IoT & Simulator Sensor** | Simulator 20 truk di 4 koridor jalan nyata OSRM Jawa Timur (1 Hz/truk), 4 data kotor terkontrol, & backfill 7 hari | `src/app/routes_data.py`, `src/app/domain.py`, `src/app/simulator.py`, `src/app/backfill.py` |
| **IoT-Kafka & Message Broker** | Eclipse Mosquitto 2.0.20 (QoS 1) dijembatani ke Apache Kafka 3.9 KRaft (topik `telematics.raw`) dengan manual ACK | `src/mosquitto/mosquitto.conf`, `src/app/mqtt_to_kafka.py` |
| **NoSQL Raw Storage (MongoDB)** | Consumer grup independen menyimpan dokumen mentah pada `raw_events` & karantina JSON rusak pada `raw_invalid` | `src/app/kafka_to_mongo.py` |
| **RDBMS Master Data (MySQL)** | MySQL 8.0 menyimpan 5 tabel master: `vehicles`, `drivers`, `routes` (GeoJSON OSRM), `driver_assignments`, & `thresholds` | `src/sql/mysql/init/01-master.sql` |
| **Stream Processing (Spark)** | PySpark 3.5.3 Structured Streaming: watermark 120s, window 1m & 15m, driving signatures, & state machine BBM | `src/app/spark_stream.py`, `src/docker/spark.Dockerfile` |
| **Batch ETL & Data Quality** | Ekstraksi MongoDB per chunk (5.000 dok), enrichment MySQL, deteksi 4 aturan DQ Pandas, & rekonsiliasi ledger | `src/dags/fleet_daily.py` |
| **Orkestrasi Workflow (Airflow)** | Apache Airflow 2.10.5 LocalExecutor menjadwalkan DAG `fleet_daily` pukul 01.00 WIB dengan `catchup=True` | `src/dags/fleet_daily.py`, `src/docker/airflow.Dockerfile` |
| **Data Warehouse (Star Schema)** | PostgreSQL 16: 5 tabel dimensi, 5 tabel fakta, 2 view analitik, & 3 tabel audit DQ dengan load idempoten | `src/sql/postgres/init/02-warehouse.sql` |
| **Visualisasi & Serving (Flask)** | Dashboard Command Center lokal (peta vektor SVG offline, 8 KPI, filter interaktif, 13 API/health + `/` HTML) | `src/app/dashboard.py`, `public/index.html` |
| **Pengujian Otomatis (TDD & Kontrak)** | 22 pengujian otomatis: 10 unit test domain + 12 test ETL, DQ, Docker 14 layanan, API, & snapshot JSON | `tests/test_domain.py`, `tests/test_etl_and_api.py`, `scripts/run_demo_vscode.sh` |

---

## 2. Arsitektur Sistem dan Lingkungan 14 Layanan Docker Compose

### 2.1 Aliran Data End-to-End (Jalur Streaming dan Jalur Batch)
Sistem dirancang menggunakan arsitektur hibrida (*Lambda-style* lokal) yang memisahkan jalur pemrosesan latensi rendah (*speed layer*) dan jalur pengolahan historis menyeluruh (*batch layer*), namun berbagi sumber kebenaran aliran peristiwa yang sama dari Apache Kafka. Pemisahan ini memastikan dashboard memperoleh pembaruan lokasi dan peringatan keselamatan dalam hitungan detik, sementara perhitungan metrik tujuh hari di Star Schema tetap akurat, dapat diaudit, serta bebas dari anomali sensor.

```text
Simulator Python (20 Truk · 1 Hz · 4 Koridor Jawa Timur OSRM)
   └──MQTT (QoS 1)──▶ Mosquitto ──▶ MQTT Bridge (Manual ACK) ──▶ Kafka (telematics.raw)
                                                                       │
                       ┌───────────────────────────────────────────────┴──────────────────┐
                       ▼                                                                  ▼
       Spark Structured Streaming (Watermark 120s)                             Kafka-to-Mongo Writer
       ├─ Window 1m & 15m (realtime_windows)                                   ├─ raw_events (idempoten)
       ├─ Driving Signatures (realtime_signatures)                             └─ raw_invalid (karantina)
       └─ Fuel Drop State Machine (realtime_fuel_alerts)                                  │
                       │                                                                  ▼
                       │                   MySQL 8.0 (5 Tabel Master) ──▶ Airflow DAG (fleet_daily)
                       │                                                  [ETL Pandas + 4 Aturan DQ]
                       │                                                                  │
                       ▼                                                                  ▼
                  PostgreSQL 16 (Realtime Sink + Star Schema: 5 Dimensi, 5 Fakta, 3 Audit DQ)
                                                      │
                                                      ▼
                            Dashboard Flask (http://localhost:5000 · 13 API + Peta SVG Offline)
```

![Gambar 1 — Arsitektur Pipeline Siber-Fisik End-to-End Topik 4 Varian B (14 Layanan Docker Compose Lokal)](docs/arsitektur.png)

*Gambar 1. Arsitektur Pipeline Siber-Fisik End-to-End Topik 4 Varian B (14 Layanan Docker Compose Lokal: 12 Persisten + 2 One-Shot).*

### 2.2 Spesifikasi 14 Layanan Kontainer (12 Persisten + 2 One-Shot) dan Optimasi Memori Lokal
Agar sistem dapat dijalankan ulang secara stabil di komputer dosen maupun laptop mahasiswa dengan alokasi memori terbatas, seluruh citra kontainer dikunci versinya dan disetel batas memorinya secara eksplisit (total konsumsi RAM *steady-state* seluruh layanan terukur sekitar **1,57 GiB** pada Docker Desktop VM 2,81 GiB). Pemilihan `apache/kafka-native:3.9.0` berbasis GraalVM tanpa ZooKeeper memangkas kebutuhan memori Kafka secara signifikan dan mempercepat waktu siap broker di bawah 3 detik.

| Layanan | Image / Runtime | Port Host → Kontainer | Fungsi dan Penyetelan Sumber Daya |
| :--- | :--- | :--- | :--- |
| `mqtt` | `eclipse-mosquitto:2.0.20` | `1883 → 1883` | Broker MQTT QoS 1 dengan persistensi disk & healthcheck `$$SYS/broker/uptime` |
| `kafka` | `apache/kafka-native:3.9.0` | `9092 → 9092` | Broker + Controller KRaft 1 node (GraalVM native, ~145 MB RAM) |
| `mongo` | `mongo:7.0` | `27018 → 27017` | Raw store JSON (`--wiredTigerCacheSizeGB 0.25`, healthcheck Unix socket) |
| `mysql` | `mysql:8.0` | `3307 → 3306` | Master database (`--innodb-buffer-pool-size=64M`, `mysql_native_password`, TCP healthcheck) |
| `postgres` | `postgres:16-bookworm` | `5433 → 5432` | Database `fleet_warehouse` (Star Schema + realtime sink) & metadata `airflow` |
| `mqtt-bridge` | `pid4b-app:latest` (Py 3.11) | Internal | Bridge `fleet/+/telemetry` → Kafka `telematics.raw` (manual ACK) |
| `raw-writer` | `pid4b-app:latest` (Py 3.11) | Internal | Consumer Kafka → MongoDB `raw_events` & `raw_invalid` (idempoten offset) |
| `backfill` | `pid4b-app:latest` (Py 3.11) | One-shot Init | Pembangkit historis 7 hari otomatis & pemuat Star Schema saat boot pertama (`Exited 0`) |
| `simulator` | `pid4b-app:latest` (Py 3.11) | Internal | Publisher live 20 truk @ 1 Hz (20 pesan/detik) + injeksi 4 data kotor |
| `spark` | `pid4b-spark:latest` (3.5.3) | Internal | Spark Structured Streaming (`JAVA_TOOL_OPTIONS=-Xmx384m`, Kafka JAR lokal) |
| `airflow-init` | `pid4b-airflow:latest` (2.10.5) | One-shot Init | Migrasi database metadata Airflow & pembuatan akun admin lokal (`Exited 0`) |
| `airflow-scheduler` | `pid4b-airflow:latest` (2.10.5) | Internal | Scheduler DAG `fleet_daily` (`LocalExecutor`, `PARSING_PROCESSES=1`) |
| `airflow-webserver` | `pid4b-airflow:latest` (2.10.5) | `8080 → 8080` | Web UI Apache Airflow (`http://localhost:8080`, login lokal: `admin` / `admin`, healthcheck `/health`) |
| `dashboard` | `pid4b-app:latest` (Flask 3.1) | `5000 → 5000` | Web Command Center & 13 endpoint API/health + `/` HTML (`http://localhost:5000`) |

### 2.3 Cuplikan Kode Orkestrasi Docker Compose dan Dockerfile Aplikasi
Berkas `docker-compose.yml` menggunakan `env_file` bertingkat (`.env.example` wajib + `.env` opsional) dan fallback `${VAR:-default}` sehingga sistem dapat dijalankan langsung memakai perintah standar `docker compose up` tanpa menyalin `.env` secara manual, sementara kredensial khusus lokal tetap bisa di-override melalui `.env` (yang diabaikan oleh `.gitignore`).

```yaml
# Cuplikan 1 — docker-compose.yml (Orkestrasi Layanan, Zero-Config Fallback, & Batas Memori)
x-app: &app
  image: pid4b-app:latest
  build:
    context: .
    dockerfile: src/docker/app.Dockerfile
  env_file:
    - path: .env.example
      required: true
    - path: .env
      required: false

services:
  mqtt:
    image: eclipse-mosquitto:2.0.20
    ports: ["1883:1883"]
    volumes:
      - ./src/mosquitto/mosquitto.conf:/mosquitto/config/mosquitto.conf:ro
    healthcheck:
      test: ["CMD", "mosquitto_sub", "-h", "localhost", "-t", "$$SYS/broker/uptime", "-C", "1", "-W", "3"]
  kafka:
    image: apache/kafka-native:3.9.0
    environment:
      KAFKA_NODE_ID: 1
      KAFKA_PROCESS_ROLES: broker,controller
      KAFKA_ADVERTISED_LISTENERS: PLAINTEXT://kafka:9092
      KAFKA_AUTO_CREATE_TOPICS_ENABLE: "true"
  mongo:
    image: mongo:7.0
    command: ["mongod", "--wiredTigerCacheSizeGB", "0.25", "--bind_ip_all"]
    healthcheck:
      test: ["CMD-SHELL", "test -S /tmp/mongodb-27017.sock"]
  mysql:
    image: mysql:8.0
    command: ["--default-authentication-plugin=mysql_native_password", "--innodb-buffer-pool-size=64M", "--performance-schema=OFF"]
    volumes:
      - ./src/sql/mysql/init:/docker-entrypoint-initdb.d:ro
    healthcheck:
      test: ["CMD-SHELL", "mysqladmin ping -h 127.0.0.1 --protocol=TCP -u$${MYSQL_USER} -p$${MYSQL_PASSWORD} --silent"]
```

```dockerfile
# Cuplikan 2 — src/docker/app.Dockerfile (Image Python 3.11 Non-Root dengan Unit Test Terintegrasi)
FROM python:3.11-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/workspace
WORKDIR /workspace
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && pip install --no-cache-dir cryptography==43.0.3
COPY src/app ./app
COPY src/dags ./dags
COPY tests ./tests
COPY .env.example docker-compose.yml vercel.json ./
COPY public ./public
RUN useradd --create-home --uid 10001 appuser && mkdir -p /data/manifests \
    && chown -R appuser:appuser /workspace /data
USER appuser
```

---

## 3. Simulator Telematika, Geometri Rute, dan Ingesti Data

### 3.1 Geometri Empat Koridor Jalan Nyata Jawa Timur dan Profil 20 Armada
Posisi 20 unit truk (`TRK-001` hingga `TRK-020`) bergerak mengikuti *polyline* jalan raya dan jalan tol nyata di Jawa Timur dari OpenStreetMap/OSRM yang disederhanakan dengan algoritma Douglas-Peucker (toleransi 25 meter) dan disimpan lokal pada `src/app/routes_data.py` serta tabel `routes` MySQL.

| Kode Koridor | Lintasan Jalan Nyata Jawa Timur | Panjang | Titik OSRM | Armada Ditugaskan |
| :--- | :--- | :---: | :---: | :--- |
| `RTE-SBY-MLG` | Surabaya – Sidoarjo – Pandaan – Malang | 88,10 km | 104 titik | `TRK-001, 005, 009, 013, 017` |
| `RTE-SBY-PBL` | Surabaya – Gempol – Pasuruan – Probolinggo | 102,57 km | 86 titik | `TRK-002, 006, 010, 014, 018` |
| `RTE-SBY-JBG` | Surabaya – Mojokerto – Jombang | 84,51 km | 122 titik | `TRK-003, 007, 011, 015, 019` |
| `RTE-SBY-TBN` | Surabaya – Gresik – Lamongan – Tuban | 93,64 km | 84 titik | `TRK-004, 008, 012, 016, 020` |

### 3.2 Kontrak Skema Pesan JSON dan Pembangkitan Event Deterministik
Setiap pesan yang dipublikasikan ke topik MQTT `fleet/<device_id>/telemetry` lalu dijembatani ke topik Kafka `telematics.raw` mengikuti kontrak skema JSON versi 1 berikut (bebas dari label anomali bocor; *truth ledger* disimpan terpisah di `/data/injection-ledger.jsonl`):

```json
{
  "schema_version": 1,
  "event_id": "2c8d45f1-82b0-5d91-b41c-9e87e9a12b34",
  "device_id": "DEV-001",
  "device_type": "telematics",
  "vehicle_id": "TRK-001",
  "driver_id": "DRV-001",
  "route_id": "RTE-SBY-MLG",
  "trip_id": "TRIP-001-2026-11-23",
  "sequence_no": 120,
  "timestamp": "2026-11-23T01:02:00Z",
  "produced_at": "2026-11-23T01:02:00Z",
  "data": {
    "lat": -7.362415,
    "lon": 112.728940,
    "speed_kmh": 68.420,
    "fuel_l": 271.7800,
    "fuel_pct": 84.9313,
    "engine_temp_c": 90.45,
    "rpm": 2731.6,
    "accel_ms2": 0.412
  }
}
```

```python
# Cuplikan 3 — src/app/domain.py (Interpolasi Rute OSRM, Kontrak JSON, & Injeksi 4 Data Kotor)
def make_event(vehicle_number: int, sequence_no: int, event_time: datetime,
               seed: int, scenario: str = "demo") -> dict[str, Any]:
    if event_time.tzinfo is None:
        raise ValueError("event_time must be timezone-aware")
    vehicle_id = f"TRK-{vehicle_number:03d}"
    device_id = f"DEV-{vehicle_number:03d}"
    driver_id = f"DRV-{vehicle_number:03d}"
    route_id = vehicle_route_id(vehicle_number)
    latitude, longitude = route_position(route_id, progress)
    timestamp = event_time.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    local_date = event_time.astimezone(WIB).date()
    event_id = str(uuid5(NAMESPACE_URL, f"pid-4b:{device_id}:{sequence_no}:{timestamp}"))
    return {
        "schema_version": 1, "event_id": event_id, "device_id": device_id,
        "device_type": "telematics", "vehicle_id": vehicle_id, "driver_id": driver_id,
        "route_id": route_id, "trip_id": f"TRIP-{vehicle_number:03d}-{local_date.isoformat()}",
        "sequence_no": sequence_no, "timestamp": timestamp, "produced_at": timestamp,
        "data": {
            "lat": round(latitude, 6), "lon": round(longitude, 6),
            "speed_kmh": round(speed, 3), "fuel_l": round(fuel_l, 4),
            "fuel_pct": 100.0 * round(fuel_l, 4) / tank_capacity_l,
            "engine_temp_c": round(90.0 + rng.uniform(-2.0, 2.0), 2),
            "rpm": round(1500.0 + speed * 18.0, 1), "accel_ms2": round(accel, 3),
        },
    }

def inject_anomalies(event: dict[str, Any], rng: random.Random,
                     rates: dict[str, float]) -> tuple[dict[str, Any], list[str]]:
    injected = {**event, "data": dict(event["data"])}
    labels: list[str] = []
    for anomaly, rate in rates.items():
        if rng.random() >= rate:
            continue
        if anomaly == "missing":
            injected["data"].pop("engine_temp_c", None)
        elif anomaly == "gps_jump":
            injected["data"]["lat"] = min(89.0, injected["data"]["lat"] + 0.2)
        elif anomaly == "out_of_order":
            ts = datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00"))
            injected["timestamp"] = (ts - timedelta(seconds=3)).isoformat().replace("+00:00", "Z")
        labels.append(anomaly)
    return injected, labels
```

### 3.3 Publikasi Live MQTT QoS 1, Bridge ke Kafka, dan Arsip Idempoten MongoDB
Layanan `src/app/simulator.py` menerbitkan 20 pesan/detik dengan QoS 1 (`wait_for_publish(timeout=10)`). Layanan `src/app/mqtt_to_kafka.py` mengaktifkan `manual_ack=True` sehingga ACK ke broker Mosquitto hanya dikirim setelah Kafka mengonfirmasi penyimpanan pada topik `telematics.raw`. Selanjutnya, `src/app/kafka_to_mongo.py` mengarsipkan dokumen ke MongoDB `raw_events` (dan `raw_invalid` jika JSON rusak) dengan *unique compound index* `(source.topic, source.partition, source.offset)` sebelum `consumer.commit()`.

```python
# Cuplikan 4 — src/app/mqtt_to_kafka.py & src/app/kafka_to_mongo.py (Manual ACK & Upsert Idempoten)
# --- src/app/mqtt_to_kafka.py ---
def on_message(client: mqtt.Client, userdata: object, message: mqtt.MQTTMessage) -> None:
    try:
        value = json.loads(message.payload.decode("utf-8"))
        producer.send("telematics.raw", key=value["device_id"], value=value).get(timeout=30)
        client.ack(message.mid, message.qos)
    except Exception:
        client.disconnect()
        raise

# --- src/app/kafka_to_mongo.py ---
raw_events.create_index(
    [("source.topic", 1), ("source.partition", 1), ("source.offset", 1)], unique=True
)
key = {"source.topic": msg.topic, "source.partition": msg.partition, "source.offset": msg.offset}
operation = UpdateOne(key, {"$setOnInsert": {"payload": payload, "source": source}}, upsert=True)
if valid_ops:
    raw_events.bulk_write(valid_ops, ordered=False)
if batches:
    try:
        consumer.commit()
    except CommitFailedError:
        pass
```

---

## 4. Pemrosesan Aliran Real-Time (Spark Structured Streaming)

### 4.1 Watermark 120 Detik dan Tumbling Window 1 Menit & 15 Menit
Layanan `spark` (`src/app/spark_stream.py`) membaca aliran JSON dari topik Kafka `telematics.raw` menggunakan PySpark 3.5.3 dan menerapkan `.withWatermark("event_time", "120 seconds")` tepat satu kali sebelum deduplikasi `event_id`. Penggunaan agregat `max_by("speed_kmh", "event_time")` sebagai `last_speed_kmh` menjamin status bergerak (`> 1 km/jam`) dan berhenti (`<= 1 km/jam`) saling lepas sehingga jumlah unit selalu tepat 20 truk.

```python
# Cuplikan 5 — src/app/spark_stream.py (Watermark 120s, Tumbling Window, & Batch Upsert execute_values)
stream = (
    parsed.withWatermark("event_time", "120 seconds")
    .dropDuplicates(["event_id"])
)

def _windows(source: DataFrame, minutes: int) -> DataFrame:
    return (
        source.groupBy(window(col("event_time"), f"{minutes} minutes"), col("vehicle_id"))
        .agg(
            avg("speed_kmh").alias("avg_speed_kmh"),
            max_by("speed_kmh", "event_time").alias("last_speed_kmh"),
            count("*").alias("event_count"),
        )
        .select(
            lit(minutes).alias("window_minutes"),
            col("window.start").alias("window_start"),
            col("window.end").alias("window_end"),
            col("vehicle_id"), col("avg_speed_kmh"), col("last_speed_kmh"), col("event_count"),
        )
    )
```

### 4.2 Deteksi Real-Time Driving Signatures dan State Machine Penurunan BBM
Melalui `foreachPartition` (`_persist_events`), Spark secara atomik memperbarui `realtime_latest`, mencatat pelanggaran `realtime_signatures` (`< -3,5 m/s²`, `> 3,0 m/s²`, `> 90,0 km/jam`), dan mengevaluasi state machine `fuel_monitor_state` untuk mendeteksi penurunan BBM `> 10%` dalam `<= 300 detik` saat berhenti (`speed <= 1 km/jam`, radius Haversine `<= 30 m`, jeda sampel `<= 10 s`).

```python
# Cuplikan 6 — src/app/spark_stream.py (Deteksi Signature Real-Time & State Machine Alert BBM Berhenti)
if event_time is not None and event_time.tzinfo is None:
    event_time = event_time.replace(tzinfo=timezone.utc)
if row.speed_kmh is not None and row.accel_ms2 is not None:
    if row.accel_ms2 < -3.5:
        signature_rows.append((row.event_id, "harsh_braking", vid, event_time, row.accel_ms2, -3.5))
    if row.accel_ms2 > 3.0:
        signature_rows.append((row.event_id, "harsh_acceleration", vid, event_time, row.accel_ms2, 3.0))
    if row.speed_kmh > 90.0:
        signature_rows.append((row.event_id, "overspeed", vid, event_time, row.speed_kmh, 90.0))

if stop_start_time is None or stop_start_lat is None or stop_start_lon is None:
    stop_start_time, stop_start_event_id, stop_start_fuel = event_time, row.event_id, row.fuel_l
    stop_start_lat, stop_start_lon, alert_emitted = row.latitude, row.longitude, False
elif (not alert_emitted and 0 < duration <= 300 and stop_start_fuel > 0
      and (stop_start_fuel - row.fuel_l) / denom > 0.10):
    alert_id = str(uuid5(NAMESPACE_URL, f"pid4b:fuel:{vid}:{stop_start_event_id}"))
    drop_pct = 100.0 * (stop_start_fuel - row.fuel_l) / denom
    fuel_alert_rows.append((alert_id, vid, event_time, stop_start_event_id,
                            stop_start_fuel, row.fuel_l, drop_pct, row.latitude, row.longitude, rule_desc))
    alert_emitted = True
```

| Tabel Sink Streaming | Metrik Hasil Verifikasi Aktual |
| :--- | :--- |
| `realtime_windows` | Window 1m: 1.600 baris (rata-rata 57,03 km/jam); Window 15m: 140 baris (rata-rata 57,04 km/jam) |
| `realtime_signatures` | `harsh_braking`: 77 event (`-4,20` s/d `-3,60 m/s²`); `harsh_acceleration`: 40 event (`3,10–3,60`); `overspeed`: 40 event (`90,10–94,80`) |
| `realtime_fuel_alerts` | Terdeteksi real-time pada `TRK-001`, `TRK-006`, `TRK-014` dengan penurunan `-12,02%` hingga `-12,06%` (mis. `271,78 L → 239,00 L`) |

---

## 5. Basis Data Referensi MySQL, Orkestrasi Airflow, dan Audit Data Quality

### 5.1 Struktur Data Induk MySQL 8.0
Basis data referensi MySQL (`src/sql/mysql/init/01-master.sql`) diinisialisasi otomatis saat kontainer pertama kali menyala dan menyimpan lima tabel master: `vehicles` (20 truk), `drivers` (20 pengemudi), `routes` (4 rute OSRM beserta `geometry_json`), `driver_assignments`, serta `thresholds` (8 ambang batas operasional).

```sql
-- Cuplikan 7 — src/sql/mysql/init/01-master.sql (Skema Tabel Master & Parameter Ambang Batas)
CREATE TABLE IF NOT EXISTS vehicles (
    vehicle_id VARCHAR(32) PRIMARY KEY, device_id VARCHAR(32) NOT NULL UNIQUE,
    license_plate VARCHAR(32) NOT NULL, route_id VARCHAR(32) NOT NULL, tank_capacity_l DOUBLE NOT NULL
);
CREATE TABLE IF NOT EXISTS thresholds (
    rule_name VARCHAR(64) PRIMARY KEY, threshold_value DOUBLE NOT NULL, unit VARCHAR(64) NOT NULL
);
INSERT INTO thresholds (rule_name, threshold_value, unit) VALUES
    ('overspeed_kmh', 90.0, 'km/h'), ('harsh_braking_ms2', -3.5, 'm/s^2'),
    ('harsh_acceleration_ms2', 3.0, 'm/s^2'), ('fuel_drop_fraction', 0.10, 'fraction of starting fuel'),
    ('gps_jump_max_speed_kmh', 160.0, 'km/h'), ('stop_speed_max_kmh', 1.0, 'km/h'),
    ('stop_radius_max_m', 30.0, 'meters'), ('stop_window_max_sec', 300.0, 'seconds');
```

### 5.2 Pipeline Batch ETL Pandas Per-Chunk dan DAG Apache Airflow (`fleet_daily`)
Berkas `src/dags/fleet_daily.py` menjadwalkan DAG `fleet_daily` di Apache Airflow 2.10.5 setiap hari pukul 01.00 WIB (`schedule="0 1 * * *"`, `Asia/Jakarta`, `catchup=True`, `max_active_runs=1`). Ekstraksi MongoDB dilakukan bertahap sebesar `CHUNK_SIZE = 5.000` dokumen agar pemakaian RAM tetap rendah, diperkaya dengan MySQL master, dievaluasi oleh empat detektor DQ tanpa membaca *ledger*, lalu direkonsiliasi terhadap `/data/injection-ledger.jsonl` ke dalam `dq_rule_metrics`.

```python
# Cuplikan 8 — src/dags/fleet_daily.py (Deteksi 4 Aturan Data Quality & Definisi Airflow DAG)
# 1. Deduplikasi berdasarkan event_id dalam batch harian
duplicate_mask = valid_id & (frame.duplicated("event_id", keep="first") | frame["event_id"].isin(seen_event_ids))
# 2. Deteksi sensor wajib hilang (missing)
missing_mask = frame["data_engine_temp_c"].isna() | frame["data_fuel_l"].isna()
# 3. Deteksi out_of_order & gps_jump berbasis kecepatan implisit Haversine (> 160 km/jam)
elapsed = (row.event_time - previous_time).total_seconds()
distance_m = _haversine_m(previous_lat, previous_lon, float(row.latitude), float(row.longitude))
is_ooo = elapsed < 0
is_jump = (distance_m > 5000.0) if elapsed <= 0 else ((distance_m / elapsed * 3.6) > 160.0)

with DAG(
    dag_id="fleet_daily",
    start_date=pendulum.datetime(2026, 11, 16, tz="Asia/Jakarta"),
    schedule="0 1 * * *", catchup=True, max_active_runs=1,
    default_args={"owner": "pid4b", "retries": 2, "retry_delay": timedelta(minutes=2)},
) as dag:
    PythonOperator(task_id="extract_transform_load_and_audit", python_callable=load_fleet_day)
```

### 5.3 Hasil Rekonsiliasi Data Quality 7 Hari (Disisipkan vs Tertangkap)
Dari **148.128 dokumen mentah** hasil backfill 7 hari (146.720 event dasar + 1.408 pesan duplikat), seluruh **7.055 gangguan** pada 4 aturan berhasil dideteksi dan ditangani dengan **0 False Positive dan 0 False Negative (Precision 100,00%, Recall 100,00%)**.

| Aturan Data Quality | Disisipkan | Tertangkap | TP | FP | FN | Precision | Recall | Tindakan Penanganan |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `missing` | 1.395 | 1.395 | 1.395 | 0 | 0 | **100,00%** | **100,00%** | *Flagged* di `dq_audit` |
| `duplicate` | 1.408 | 1.408 | 1.408 | 0 | 0 | **100,00%** | **100,00%** | Deduplikasi di DW, raw utuh |
| `gps_jump` | 1.438 | 1.438 | 1.438 | 0 | 0 | **100,00%** | **100,00%** | Karantina (`> 160 km/jam`) |
| `out_of_order` | 2.814 | 2.814 | 2.814 | 0 | 0 | **100,00%** | **100,00%** | Karantina (timestamp mundur) |
| **TOTAL 7 HARI** | **7.055** | **7.055** | **7.055** | **0** | **0** | **100,00%** | **100,00%** | **Akurasi Sempurna (0 FP, 0 FN)** |

---

## 6. Perancangan dan Pemuatan Data Warehouse (Star Schema)

### 6.1 Arsitektur Dimensi, Fakta, dan Idempotensi Pemuatan
Data Warehouse pada PostgreSQL 16 (`src/sql/postgres/init/02-warehouse.sql`) terdiri atas **5 tabel dimensi** (`dim_vehicle`, `dim_driver`, `dim_route`, `dim_date` + view `dim_time`, dan `dim_location`), **5 tabel fakta** (`fact_telematics`, `fact_trip`, `fact_driving_events`, `fact_fuel_alerts`, `fact_driver_daily`), **2 view analitik** (`driving_signature_episodes` dan `driver_daily_scores`), serta **3 tabel audit DQ** (`dq_runs`, `dq_audit`, `dq_rule_metrics`). Seluruh `INSERT` memakai `ON CONFLICT DO UPDATE` agar re-run Airflow 100% idempoten.

![Gambar 2 — Skema Star Schema Data Warehouse PostgreSQL 16](docs/star-schema.png)

*Gambar 2. Skema Star Schema Data Warehouse PostgreSQL 16 (5 Dimensi, 5 Fakta, 2 View Analitik, & 3 Tabel Audit DQ).*

```sql
-- Cuplikan 9 — src/sql/postgres/init/02-warehouse.sql (Tabel Fakta Inti & View Episode Signature)
CREATE TABLE IF NOT EXISTS fact_telematics (
    event_id TEXT PRIMARY KEY,
    vehicle_key BIGINT NOT NULL REFERENCES dim_vehicle(vehicle_key),
    driver_key BIGINT NOT NULL REFERENCES dim_driver(driver_key),
    route_key BIGINT REFERENCES dim_route(route_key),
    date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    location_key BIGINT NOT NULL REFERENCES dim_location(location_key),
    trip_id TEXT, event_time TIMESTAMPTZ NOT NULL,
    latitude DOUBLE PRECISION NOT NULL, longitude DOUBLE PRECISION NOT NULL,
    speed_kmh DOUBLE PRECISION, fuel_l DOUBLE PRECISION, engine_temp_c DOUBLE PRECISION,
    accel_ms2 DOUBLE PRECISION, distance_km DOUBLE PRECISION NOT NULL DEFAULT 0,
    fuel_consumed_l DOUBLE PRECISION NOT NULL DEFAULT 0,
    dq_status TEXT NOT NULL, load_run_id TEXT NOT NULL
);

CREATE OR REPLACE VIEW driving_signature_episodes AS
WITH ordered_events AS (
    SELECT e.*,
           CASE WHEN LAG(event_time) OVER w IS NULL
                  OR event_time - LAG(event_time) OVER w > INTERVAL '30 seconds'
                THEN 1 ELSE 0 END AS starts_episode
    FROM fact_driving_events e
    WINDOW w AS (PARTITION BY vehicle_key, driver_key, signature_type ORDER BY event_time, event_id)
) ...
```

| Nama Tabel Star Schema | Jenis | Jumlah Baris (7 Hari) | Keterangan Grain Data |
| :--- | :---: | :---: | :--- |
| `dim_vehicle` | Dimensi | 20 baris | 20 unit truk, plat nomor, koridor, & kapasitas tangki |
| `dim_driver` | Dimensi | 20 baris | 20 pengemudi aktif armada logistik |
| `dim_route` | Dimensi | 4 baris | 4 koridor jalan Jawa Timur (OSRM) |
| `dim_date` (view `dim_time`) | Dimensi | 7 baris | Periode operasional 17–23 November 2026 WIB |
| `dim_location` | Dimensi | 31.655 baris | Grid koordinat spasial 4 angka di belakang koma (~11 m) |
| `fact_telematics` | Fakta | 142.499 baris | 1 baris per event sensor valid (jarak 63.194,09 km) |
| `fact_trip` | Fakta | 140 baris | 1 baris per perjalanan harian (20 truk × 7 hari) |
| `fact_driving_events` | Fakta | 3.064 baris | Peristiwa *harsh braking*, *harsh accel*, & *overspeed* |
| `fact_fuel_alerts` | Fakta | 21 baris | Episode penurunan BBM `> 10%` saat berhenti (3 truk × 7 hari) |
| `fact_driver_daily` | Fakta | 140 baris | Rekap harian jarak, penalti, efisiensi km/L, & skor 0–100 |

---

## 7. Implementasi Tantangan Signature dan Tiga Temuan Analitik 7 Hari

### 7.1 Implementasi Aturan Bisnis Tantangan Signature Varian 4B
Tantangan signature Topik 4B terdiri atas: (1) perhitungan **skor perilaku pengemudi** berbasis bobot penalti per 100 km (`harsh_braking × 3`, `harsh_acceleration × 2`, `overspeed × 1`, syarat jarak minimal `10 km`), serta (2) **deteksi penurunan BBM `> 10%`** dalam jendela `<= 5 menit` saat truk berhenti (`speed <= 1 km/jam`, perpindahan `<= 30 m`, jeda `<= 10 s`).

```python
# Cuplikan 10 — src/app/domain.py (Rumus Skor Pengemudi & Detektor Penurunan BBM Berhenti)
def calculate_driver_score(distance_km: float, harsh_braking_count: int,
                           harsh_acceleration_count: int, overspeed_count: int,
                           min_qualifying_km: float = 10.0) -> float | None:
    if distance_km <= 0 or distance_km < min_qualifying_km:
        return None
    penalty_points = 3 * harsh_braking_count + 2 * harsh_acceleration_count + 1 * overspeed_count
    raw_score = 100.0 - 100.0 * penalty_points / float(distance_km)
    return round(max(0.0, min(100.0, raw_score)), 2)

def evaluate_stopped_fuel_drop(start_fuel_l, end_fuel_l, duration_seconds, max_speed_kmh,
                               displacement_m, max_gap_seconds, tank_capacity_l=300.0,
                               mode="relatif_fuel_awal") -> dict[str, Any]:
    if (start_fuel_l is None or end_fuel_l is None or max_speed_kmh > 1.0
        or displacement_m > 30.0 or max_gap_seconds > 10.0
        or not (0 < duration_seconds <= 300.0) or end_fuel_l >= start_fuel_l):
        return {"triggered": False, "drop_pct": 0.0, "mode": mode}
    denom = tank_capacity_l if mode == "relatif_kapasitas" else start_fuel_l
    drop_pct = round(100.0 * (start_fuel_l - end_fuel_l) / denom, 2)
    return {"triggered": (start_fuel_l - end_fuel_l) / denom > 0.10, "drop_pct": drop_pct, "mode": mode}
```

### 7.2 Temuan 1 — Peringkat Perilaku Pengemudi Terbaik dan Terburuk (7 Hari)
Agregasi `fact_driver_daily` selama 7 hari (**63.194,09 km** total jarak armada) menunjukkan kesenjangan disiplin berkendara yang tajam: kelompok pengemudi teladan (`DRV-007`, `DRV-011`, `DRV-003`) meraih skor sempurna **100,00** tanpa satu pun pelanggaran di atas 3.440 km, sedangkan `DRV-020` (Darmawan Putra) mencatat skor terendah **53,12** akibat 223 *harsh braking*, 222 *harsh acceleration*, dan 224 *overspeed* (penalti 46,88 poin/100 km).

| Kategori | ID & Nama Pengemudi | Truk & Rute | Jarak 7 Hari | Braking / Accel / Over | Skor / 100 | Efisiensi |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **Terbaik #1** | `DRV-007` (Rizky Pratama) | `TRK-007` · SBY-JBG | 3.442,60 km | 0 / 0 / 0 | **100,00** | 4,49 km/L |
| **Terbaik #2** | `DRV-011` (Teguh Purnomo) | `TRK-011` · SBY-JBG | 3.442,22 km | 0 / 0 / 0 | **100,00** | 4,32 km/L |
| **Terbaik #3** | `DRV-003` (Slamet Riyadi) | `TRK-003` · SBY-JBG | 3.440,48 km | 0 / 0 / 0 | **100,00** | 4,68 km/L |
| **Terburuk #18** | `DRV-012` (Surya Saputra) | `TRK-012` · SBY-TBN | 2.852,92 km | 113 / 117 / 116 | **75,85** | 2,63 km/L |
| **Terburuk #19** | `DRV-001` (Budi Santoso) | `TRK-001` · SBY-MLG | 3.070,51 km | 224 / 221 / 226 | **56,36** | 2,72 km/L |
| **Terburuk #20** | `DRV-020` (Darmawan Putra) | `TRK-020` · SBY-TBN | 2.851,89 km | 223 / 222 / 224 | **53,12** | 2,43 km/L |

### 7.3 Temuan 2 — Efisiensi BBM Armada (3,40 km/L) dan Isolasi 21 Episode Kehilangan BBM
1. **Korelasi Gaya Mengemudi vs Konsumsi BBM:** 5 pengemudi teladan mencapai rata-rata **4,53 km/L** (tertinggi **4,68 km/L** pada `TRK-003`), sedangkan 5 pengemudi agresif hanya **2,76 km/L** (terendah **2,43 km/L** pada `TRK-020`) atau **39% lebih boros**.
2. **Isolasi 21 Episode Kehilangan BBM Berhenti:** Terdeteksi tepat **21 episode** penurunan BBM `> 10%` saat berhenti pada `TRK-001`, `TRK-006`, dan `TRK-014` (7 episode/truk, kehilangan `32,77–38,87 L` per kejadian). Karena ETL hanya menghitung konsumsi bergerak pada `speed_kmh > 1,0` dengan penurunan `<= 2,0 L` per langkah, kehilangan `272,11 L` pada `TRK-014` terisolasi bersih sehingga efisiensi mesinnya tetap akurat di **3,47 km/L**.

| Unit Truk | Koridor | Jarak Valid (7 Hari) | BBM Bergerak (L) | Efisiensi (km/L) | Alert BBM Berhenti |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `TRK-001` | `RTE-SBY-MLG` | 3.070,51 km | 1.127,74 L | 2,72 km/L | 7 episode (`-12,06%`) |
| `TRK-006` | `RTE-SBY-PBL` | 3.270,68 km | 1.082,63 L | 3,02 km/L | 7 episode (`-12,06%`) |
| `TRK-014` | `RTE-SBY-PBL` | 3.270,45 km | 942,47 L | 3,47 km/L | 7 episode (`-12,04%`) |
| `TRK-020` | `RTE-SBY-TBN` | 2.851,89 km | 1.173,94 L | 2,43 km/L | 0 episode |
| `TRK-003` | `RTE-SBY-JBG` | 3.440,48 km | 735,15 L | 4,68 km/L | 0 episode |
| **ARMADA (20 Truk)** | **4 Koridor** | **63.194,09 km** | **18.567,39 L** | **3,40 km/L** | **21 episode total** |

### 7.4 Temuan 3 — Dampak Kuantitatif Karantina GPS Jump terhadap Integritas Jarak dan Skor
Simulator menyisipkan **1.438 insiden `gps_jump`** berupa lompatan lintang `+0,2°` (~22,24 km satu arah atau **44,48 km pulang-pergi** saat titik berikutnya kembali ke rute asli). Tanpa karantina berbasis kecepatan implisit Haversine (`> 160 km/jam`), total jarak tempuh 7 hari (`63.194,09 km`) akan mengalami **inflasi palsu `1.438 × 44,48 km = 63.962,24 km (+101,2%)`**. Karena jarak menjadi penyebut rumus skor, pembengkakan 2× lipat tersebut akan memalsukan skor pengemudi terburuk `DRV-020` dari **53,12** menjadi tampak seolah-olah **76,56**. Karantina 100% atas `gps_jump` dan 2.814 `out_of_order` menjaga integritas analitik secara penuh.

---

## 8. Visualisasi Dashboard Flask dan Live Showcase

Dashboard Command Center (`src/app/dashboard.py`) berjalan pada `http://localhost:5000` dengan **13 endpoint API & healthcheck** (`/healthz`, `/api/health`, `/api/summary`, `/api/routes`, `/api/latest`, `/api/windows`, `/api/window-kpis`, `/api/signatures`, `/api/fuel-alerts`, `/api/warehouse-summary`, `/api/driver-ranking`, `/api/fuel-economy`, `/api/dq-summary`) ditambah halaman utama HTML (`/`). Peta 4 koridor Jawa Timur dirender secara vektor menggunakan **SVG lokal (100% offline-safe)**, jendela 7 hari dikunci dinamis pada `MAX(local_date)` di `dim_date`, dan metrik DQ disaring menggunakan `DISTINCT ON (interval_start)` agar tahan *re-run*.

```python
# Cuplikan 11 — src/app/dashboard.py (Penguncian Jendela 7 Hari & Deduplikasi Metrik DQ)
def _latest_warehouse_date():
    rows = _fetch("SELECT MAX(local_date) AS max_date FROM dim_date")
    return rows[0]["max_date"] if (rows and rows[0].get("max_date")) else datetime.now(timezone.utc).astimezone(WIB).date()

@app.get("/api/dq-summary")
def dq_summary():
    rules = _fetch("""
        WITH latest_runs AS (
            SELECT DISTINCT ON (interval_start) run_id
            FROM dq_runs ORDER BY interval_start, completed_at DESC
        )
        SELECT m.rule_name, SUM(m.injected_count) AS injected_count,
               SUM(m.detected_count) AS detected_count,
               SUM(m.true_positive_count) AS true_positive_count,
               SUM(m.false_positive_count) AS false_positive_count,
               SUM(m.false_negative_count) AS false_negative_count,
               ROUND((100.0 * SUM(m.true_positive_count) / NULLIF(SUM(m.detected_count), 0))::numeric, 2) AS precision_pct,
               ROUND((100.0 * SUM(m.true_positive_count) / NULLIF(SUM(m.injected_count), 0))::numeric, 2) AS recall_pct
        FROM dq_rule_metrics m JOIN latest_runs lr USING (run_id)
        GROUP BY m.rule_name ORDER BY m.rule_name
    """)
    return jsonify({"runs": runs, "rules": rules})
```

![Gambar 3 — Tampilan Dashboard Fleet Telematics Command Center](docs/dashboard-live.png)

*Gambar 3. Tampilan Dashboard Fleet Telematics Command Center (Peta 4 Koridor Jawa Timur, 8 KPI, & Analitik 7 Hari).*

---

## 9. Pengujian Otomatis dan Protokol Verifikasi Reprodusibilitas

### 9.1 Pengujian Unit, ETL/DQ, dan Kontrak Infrastruktur (22/22 Tests OK)
Sebanyak **22 kasus uji otomatis** disusun pada `tests/test_domain.py` (10 unit & acceptance tests domain) dan `tests/test_etl_and_api.py` (12 test kontrak ETL, Data Quality, Docker 14 layanan, 13 API Flask, serta snapshot publik) — seluruh **22/22 test lulus (0 gagal, 0 error, 0 skip)** langsung di dalam kontainer `dashboard`.

```python
# Cuplikan 12 — tests/test_domain.py & tests/test_etl_and_api.py (Pengujian Batas Ketat & 4 Aturan DQ)
def test_signature_thresholds_are_strict(self):
    self.assertEqual(signature_types(90, -3.5), [])
    self.assertEqual(signature_types(90, 3.0), [])
    self.assertEqual(signature_types(90.1, -3.6), [
        ("harsh_braking", -3.6, -3.5), ("overspeed", 90.1, 90.0),
    ])

def test_out_of_order_does_not_false_positive_as_gps_jump_on_30s_cruise(self):
    prev = make_event(4, 180, self.base_time + timedelta(seconds=180), 42, "nominal")
    curr = make_event(4, 210, self.base_time + timedelta(seconds=210), 42, "nominal")
    dist_m = haversine_m(prev["data"]["lat"], prev["data"]["lon"],
                         curr["data"]["lat"], curr["data"]["lon"])
    elapsed = -2.0
    self.assertTrue(elapsed < 0)
    self.assertFalse((dist_m > 5000.0) if elapsed <= 0 else ((dist_m / elapsed * 3.6) > 160.0))
```

```python
# Cuplikan 13 — src/app/backfill.py & docker-compose.yml (Optimasi insert_many & MySQL TCP Healthcheck)
def _insert_batch_idempotent(collection, docs):
    for attempt in range(1, 4):
        try:
            collection.insert_many(docs, ordered=False)
            return
        except BulkWriteError as exc:
            non_dup = [e for e in exc.details.get("writeErrors", []) if e.get("code") != 11000]
            if not non_dup:
                return
            raise
        except (AutoReconnect, NetworkTimeout, ConnectionFailure):
            if attempt >= 3:
                raise
            time.sleep(2 * attempt)
```

### 9.2 Protokol Pengujian Lengkap bagi Dosen / Penguji (Standar LMS, PowerShell 5.1, & VS Code)

Antarmuka web lokal setelah sistem aktif:
- **Dashboard Fleet Command Center:** `http://localhost:5000` (tanpa login)
- **Apache Airflow Web UI:** `http://localhost:8080` (**Username:** `admin` · **Password:** `admin`)

```bash
# === OPSI STANDAR LMS (Jalan Langsung Tanpa Salin .env Manual) ===
git clone https://github.com/Bikzrtss/PID-C-4B.git
cd PID-C-4B
docker compose up -d
docker compose ps -a
```

```powershell
# === OPSI A: WINDOWS POWERSHELL 5.1 / CMD (Verifikasi 6 Tahap 1-Klik, Bebas ExecutionPolicy) ===
cd "$HOME\Documents"
git clone https://github.com/Bikzrtss/PID-C-4B.git
cd PID-C-4B
.\demo_individu.cmd
```

```bash
# === OPSI B: TERMINAL VS CODE (Git Bash / WSL / Dev Container / Linux / macOS) ===
cd ~/Documents
git clone https://github.com/Bikzrtss/PID-C-4B.git
cd PID-C-4B
bash scripts/run_demo_vscode.sh

# Perintah Uji Individual (Universal PowerShell & Bash):
docker compose exec -T dashboard python -m unittest discover -s tests -v
docker compose exec -T mongo mongosh "mongodb://fleet_app:change-me-mongo-locally@127.0.0.1:27017/fleet?authSource=admin&serverSelectionTimeoutMS=30000" --quiet --eval "printjson({raw_events: db.raw_events.estimatedDocumentCount(), raw_invalid: db.raw_invalid.estimatedDocumentCount()})"
docker compose exec -T -e MYSQL_PWD=change-me-locally mysql mysql -ufleet_app fleet -e "SELECT (SELECT COUNT(*) FROM vehicles) AS vehicles, (SELECT COUNT(*) FROM drivers) AS drivers, (SELECT COUNT(*) FROM routes) AS routes, (SELECT COUNT(*) FROM driver_assignments) AS assignments, (SELECT COUNT(*) FROM thresholds) AS thresholds;"
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT COUNT(DISTINCT date_key) AS days, COUNT(*) AS driver_daily_rows FROM fact_driver_daily;"
```

![Gambar 4 — Bukti Verifikasi Terminal VS Code Dev Container](docs/verifikasi-pipeline.png)

*Gambar 4. Bukti Verifikasi Terminal VS Code (`scripts/run_demo_vscode.sh`): 14 Layanan Sehat, 22/22 Tests OK, MongoDB, Spark, MySQL, Airflow, Star Schema 7 Hari, & 0 Error.*

![Gambar 5 — Bukti Output Aktual Smoke Test API, DQ 100%, & Spark Fuel Alerts](docs/vscode-demo-stages.png)

*Gambar 5. Bukti Output Aktual Smoke Test API (`/api/health` & `/api/summary`), Rekonsiliasi Data Quality 100%, & Deteksi Real-Time Spark Fuel Alerts (`docs/evidence/run_20261204T192423Z_0aba403.log`).*

---

## 10. Pemantauan Performa, Kendala Teknis Nyata, dan Solusi

Pada lingkungan uji Windows 11 (Docker Desktop VM RAM 2,81 GiB), seluruh 14 layanan (12 persisten + 2 one-shot) berjalan stabil dengan konsumsi steady-state **~1,57 GiB RAM**, *throughput* streaming terjaga **20 pesan/detik**, dan 22 pengujian otomatis lulus tanpa *skip*.

| No | Gejala Kendala Nyata | Akar Masalah Teknis | Solusi Perbaikan | Hasil Verifikasi |
| :-: | :--- | :--- | :--- | :--- |
| 1 | `psycopg2.InterfaceError: cursor already closed` | *Variable shadowing* antara cursor MongoDB dan PostgreSQL di `fleet_daily.py` | Ganti nama variabel MongoDB menjadi `mongo_cursor` | Ekstraksi 7 hari (148.128 dok) 0 error |
| 2 | `StreamingQueryException: Redefining watermark` | Pemanggilan `.withWatermark()` ganda di sumber & `_windows()` | Hapus watermark duplikat di `_windows()` | 3 query streaming Spark stabil |
| 3 | `TypeError` naive vs `TIMESTAMPTZ` & `NoneType` | PySpark kirim naive UTC; transisi stop awal bernilai `None` | Normalisasi UTC, guard `None`, & batch `execute_values` | Latensi `< 0,4s`, 0 traceback Spark |
| 4 | FP `gps_jump` pada `out_of_order` (interval 30s) | Pembagian jarak 30s dengan `effective_dt = 1s` menghasilkan `> 160 km/j` | Prioritaskan `out_of_order` saat `elapsed <= 0`; jump jika `> 5.000 m` | FP `gps_jump` turun dari 2.604 → **0** |
| 5 | Gagal build `ca-certificates-java` & auth MySQL 8 | `JAVA_TOOL_OPTIONS` bentrok saat `apt-get`; MySQL pakai `caching_sha2` | Pindah `ENV JVM` setelah `apt-get`; aktifkan `mysql_native_password` | Build Spark & koneksi PyMySQL 100% |
| 6 | Hitung ganda DQ saat re-run & jendela 7 hari geser | `SUM(dq_rule_metrics)` jumlahkan semua `run_id`; acuan tanggal hari ini | Filter `DISTINCT ON (interval_start)` & kunci pada `MAX(local_date)` | DQ tepat 7.055 (100%) meski re-run |
| 7 | `ImportError 'tests'` & 2 test kontrak gagal | `app.Dockerfile` belum menyalin `tests/` & file kontrak root | Salin `tests/`, `.env.example`, `docker-compose.yml`, `vercel.json`, `public/` | 22/22 test lulus di container (0 skip) |
| 8 | Bentrok port `3307/8080` & MySQL kehilangan network | Container praktikum lama pakai port sama; rollback sisakan `Networks: {}` | Stop container bentrok & auto-cleanup di `run_demo_vscode.sh` | Hostname `mysql` teresolusi 100% |
| 9 | `pymongo._OperationCancelled` saat backfill (2,8 GiB) | `UpdateOne` upsert 4.000 dok/batch picu IXSCAN 162s & putus heartbeat | Ganti `insert_many(..., ordered=False)` + toleransi `11000` + retry | Backfill 7 hari **50× lebih cepat** |
| 10 | MySQL `Connection refused` saat `down -v` | `mysqladmin ping -h localhost` pakai Unix socket saat temporary init server | Ubah healthcheck ke `--protocol=TCP -h 127.0.0.1` + retry PyMySQL | Cold start `down -v` lulus 0 error |
| 11 | `dockerd` restart & `DAGFileProcessor` terbunuh | Build paralel & boot serentak Spark/Airflow/backfill lewati 2,8 GiB | Build berurutan 3 image, startup bertahap, `PARSING_PROCESSES=1` | RAM steady ~1,57 GiB, Airflow healthy |
| 12 | `MongoServerSelectionError` 2000ms & ExecutionPolicy PS1 | `countDocuments()` lambat; PowerShell default blokir `.ps1` | Pakai `estimatedDocumentCount()`, timeout 30s, & `demo_individu.cmd` | Skrip 6 tahap `[SELESAI - 0 ERROR]` |

---

## 11. Kesimpulan, Kolaborasi Tim (9 Tiket GitHub), Rubrik, dan Pernyataan AI

### 11.1 Kesimpulan
Pipeline siber-fisik *end-to-end* untuk Topik 4 Varian B (*Fleet Telematics: Truk Logistik*) telah dibangun, dioptimalkan untuk mesin lokal berkapasitas RAM 2,8 GiB, dan diverifikasi **0 error** pada seluruh 14 layanan Docker Compose lokal (12 persisten + 2 one-shot). Sistem memenuhi skala minimum (20 truk 1 Hz di 4 koridor OSRM Jawa Timur, backfill 7 hari 148.128 raw → 142.499 fakta valid), mencapai akurasi rekonsiliasi Data Quality **100,00% (0 FP, 0 FN)**, menjawab tantangan signature secara streaming dan batch (skor `100,00` hingga `53,12`, efisiensi `3,40 km/L`, 21 alert BBM berhenti), serta lulus **22/22 pengujian otomatis**.

### 11.2 Pembagian Peran Tim & 9 Tiket Finalisasi GitHub Issues (`F01–F09` · 30 Poin/Anggota)
Lihat tracker aktif di https://github.com/Bikzrtss/PID-C-4B/issues:

| Issue | Tiket | Pemilik, NIM, & Akun GitHub | Bobot | Ruang Lingkup & Bukti Verifikasi (DoD) |
| :-: | :-: | :--- | :-: | :--- |
| `#1` | `F01` | Bimo Satrio · `245150307111060` (`@Bikzrtss`) | 10 pt | Verifikasi Docker Compose 14 layanan & log `docs/evidence/` |
| `#2` | `F02` | Bimo Satrio · `245150307111060` (`@Bikzrtss`) | 10 pt | Finalisasi Laporan Akhir (`laporan.md` & Google Docs) + `refleksi/245150307111060_BimoSatrio.md` |
| `#3` | `F03` | Vico Andhika Pratama · `245150307111034` (`@vychoophy`) | 10 pt | Rekaman Video Demo `<= 5 menit`, tautan `video-demo.link`, + `refleksi/245150307111034_VicoAndhikaPratama.md` |
| `#4` | `F04` | Shelly Pasaribu · `245150300111044` (`@shellyayanoya`) | 10 pt | Validasi Master Data MySQL (5 tabel) & Star Schema PostgreSQL 7 hari |
| `#5` | `F05` | Shelly Pasaribu · `245150300111044` (`@shellyayanoya`) | 10 pt | Validasi Spark Structured Streaming (window 1m/15m, signature, & 21 alert BBM) |
| `#6` | `F06` | Shelly Pasaribu · `245150300111044` (`@shellyayanoya`) | 10 pt | Finalisasi PPT Presentasi 11 slide Canva (`slides.pdf`) + `refleksi/245150300111044_ShellyPasaribu.md` |
| `#7` | `F07` | Vico Andhika Pratama · `245150307111034` (`@vychoophy`) | 10 pt | Uji independen ETL Pandas & 4 aturan Data Quality (Precision 100%, Recall 100%) |
| `#8` | `F08` | Vico Andhika Pratama · `245150307111034` (`@vychoophy`) | 10 pt | Validasi Apache Airflow DAG `fleet_daily` (scheduler healthy, catchup, idempotensi) |
| `#9` | `F09` | Bimo Satrio · `245150307111060` (`@Bikzrtss`) | 10 pt | Smoke test Dashboard Flask (13 API lokal), 22/22 test otomatis, & live snapshot |

### 11.3 Matriks Kepatuhan terhadap Rubrik Penilaian (100 Poin + Bonus Maks. +5)

| Komponen Penilaian | Bobot | Bukti Pemenuhan pada Repositori Ini |
| :--- | :---: | :--- |
| **1. Progres Milestone (W1, W3, W5)** | 25 | Milestone W1–W6 terdokumentasi lengkap berikut log bukti eksekusi nyata |
| **2. Sistem Final — Core Stack & Skala** | 25 | 14 layanan (`docker compose up`), 20 truk 1 Hz, backfill 7 hari, 4 aturan DQ 100% |
| **2. Sistem Final — Tantangan Signature** | 10 | *Harsh braking/accel/overspeed*, skor 0–100, & 21 alert penurunan BBM berhenti aktif |
| **2. Sistem Final — Reprodusibilitas** | 5 | 100% lokal (RAM 2,8 GiB), jalan langsung dengan `docker compose up` tanpa setup `.env` manual |
| **3. Laporan + Presentasi & Video Demo** | 20 | `laporan.md` (+ Google Docs), `slides.pdf` (11 slide Canva), & `video-demo.link` (`<= 5 menit`) |
| **4. Kontribusi Individu** | 15 | 9 GitHub Issues aktif (`#1–#9`), 3 berkas `refleksi/NIM_Nama.md`, & riwayat commit |
| **Bonus Opsional** | +5 | 22/22 pengujian otomatis pipeline (`tests/`), skrip uji 6 tahap, & live preview Vercel |

### 11.4 Pernyataan Penggunaan AI Generatif
Sesuai kebijakan akademik mata kuliah Pengolahan dan Integrasi Data, kelompok menyatakan secara terbuka bahwa perangkat bantu AI generatif—khususnya **Google Gemini (Antigravity Agentic Coding Assistant)**—digunakan selama pengerjaan proyek untuk membantu:
1. Perumusan spesifikasi teknis dan pemecahan tiket kerja (`F01–F09`).
2. Penyusunan serta optimasi kerangka kode layanan Python, SQL, dan konfigurasi Docker di dalam direktori `src/`.
3. Diagnosis dan perbaikan 12 kendala integrasi *runtime* (seperti *variable shadowing* cursor, *watermark* PySpark, optimasi `insert_many` MongoDB, healthcheck TCP MySQL 8, dan deduplikasi metrik DQ).
4. Perapian tata letak dokumentasi (`laporan.md`, Google Docs, dan presentasi Canva `slides.pdf`).

Seluruh baris kode telah dijalankan dan diverifikasi secara langsung pada stack Docker Compose lokal (Windows PowerShell 5.1 dan Terminal VS Code) hingga berstatus **0 error**, seluruh angka analitik diverifikasi terhadap kueri basis data aktual, serta dikuasai sepenuhnya oleh masing-masing anggota tim sesuai pembagian peran untuk sesi tanya jawab dosen.

---

## 12. Lampiran dan Referensi

1. **Dokumen Akademik PID:** Ketentuan Proyek Akhir PID, Rubrik Penilaian, dan Spesifikasi Topik 4 *Fleet Telematics*, Fakultas Ilmu Komputer, Universitas Brawijaya, 2026.
2. **Atribusi Geometri Jalan:** OpenStreetMap Contributors (ODbL 1.0), diarahkan melalui Open Source Routing Machine (OSRM) dan disederhanakan dengan algoritma Douglas-Peucker (toleransi 25 meter).
3. **Dokumentasi Teknologi Inti:** Apache Spark 3.5.3 Structured Streaming Programming Guide; Apache Airflow 2.10.5 Documentation; Apache Kafka 3.9 KRaft Documentation; PostgreSQL 16 & MongoDB 7.0 Reference Manuals.
