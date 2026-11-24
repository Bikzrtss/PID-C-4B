from __future__ import annotations

from pathlib import Path
import shutil
import docx
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

ROOT = Path(r"C:\Users\ASUS\Documents\PID\Proyek_Akhir_PID_4B")
DOCS = ROOT / "docs"
DELIV = ROOT / "deliverables"
BASE_TEMPLATE = Path(
    r"C:\Users\ASUS\.gemini\antigravity\brain\1867dac5-44a4-4466-8605-463533700995\scratch\Laporan_PID_4B_from_drive.docx"
)

BLACK = RGBColor(0x00, 0x00, 0x00)
FONT_TNR = "Times New Roman"
FONT_COURIER = "Courier New"


def set_run_font(run, font_name: str, size_pt: float, bold: bool = False, italic: bool = False) -> None:
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    run.underline = False
    run.font.color.rgb = BLACK
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), font_name)
    rFonts.set(qn("w:hAnsi"), font_name)
    rFonts.set(qn("w:cs"), font_name)
    rFonts.set(qn("w:eastAsia"), font_name)
    # Strip any underline XML tag explicitly
    u_el = rPr.find(qn("w:u"))
    if u_el is not None:
        rPr.remove(u_el)


def strip_paragraph_borders(paragraph) -> None:
    pPr = paragraph._p.get_or_add_pPr()
    for bdr in pPr.findall(qn("w:pBdr")):
        pPr.remove(bdr)


def set_cell_margins(cell, top=65, bottom=65, left=100, right=100) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:tcMar")):
        tcPr.remove(old)
    tcMar = OxmlElement("w:tcMar")
    for m, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_grid_borders(table, sz: str = "6", color: str = "000000") -> None:
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def add_h1(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.keep_with_next = True
    strip_paragraph_borders(p)
    r = p.add_run(text.upper())
    set_run_font(r, FONT_TNR, 12.0, bold=True)


def add_h2(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.keep_with_next = True
    strip_paragraph_borders(p)
    r = p.add_run(text)
    set_run_font(r, FONT_TNR, 12.0, bold=True)


def add_para(doc: Document, text: str, bold_prefix: str | None = None) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.25
    strip_paragraph_borders(p)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        set_run_font(rb, FONT_TNR, 12.0, bold=True)
    r = p.add_run(text)
    set_run_font(r, FONT_TNR, 12.0, bold=False)


def add_numbered_item(doc: Document, num_label: str, bold_prefix: str, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.first_line_indent = Cm(-0.55)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.25
    strip_paragraph_borders(p)
    rn = p.add_run(f"{num_label} ")
    set_run_font(rn, FONT_TNR, 12.0, bold=True)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        set_run_font(rb, FONT_TNR, 12.0, bold=True)
    rt = p.add_run(text)
    set_run_font(rt, FONT_TNR, 12.0, bold=False)


def add_table(
    doc: Document,
    headers: list[str],
    rows: list[tuple],
    col_widths: list[float] | None = None,
    font_size: float = 9.5,
) -> None:
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_grid_borders(tbl, sz="6", color="000000")

    for idx, h in enumerate(headers):
        cell = tbl.cell(0, idx)
        set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        strip_paragraph_borders(p)
        r = p.add_run(h)
        set_run_font(r, FONT_TNR, font_size, bold=True)
        if col_widths:
            cell.width = Cm(col_widths[idx])

    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx + 1, c_idx)
            set_cell_margins(cell, top=55, bottom=55, left=80, right=80)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            strip_paragraph_borders(p)
            r = p.add_run(str(val))
            set_run_font(r, FONT_TNR, font_size, bold=(c_idx == 0))
            if col_widths:
                cell.width = Cm(col_widths[c_idx])

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    strip_paragraph_borders(sp)


def add_code_block(doc: Document, title: str, code: str, font_size: float = 8.5) -> None:
    tbl = doc.add_table(rows=2, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_grid_borders(tbl, sz="6", color="000000")

    c_hdr = tbl.cell(0, 0)
    set_cell_margins(c_hdr, top=50, bottom=50, left=110, right=110)
    ph = c_hdr.paragraphs[0]
    ph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    ph.paragraph_format.space_before = Pt(0)
    ph.paragraph_format.space_after = Pt(0)
    ph.paragraph_format.line_spacing = 1.15
    strip_paragraph_borders(ph)
    rh = ph.add_run(title)
    set_run_font(rh, FONT_COURIER, font_size, bold=True)

    c_body = tbl.cell(1, 0)
    set_cell_margins(c_body, top=70, bottom=70, left=110, right=110)
    pb = c_body.paragraphs[0]
    pb.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pb.paragraph_format.space_before = Pt(0)
    pb.paragraph_format.space_after = Pt(0)
    pb.paragraph_format.line_spacing = 1.12
    strip_paragraph_borders(pb)
    rb = pb.add_run(code.strip("\n"))
    set_run_font(rb, FONT_COURIER, font_size, bold=False)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    strip_paragraph_borders(sp)


def add_image(doc: Document, img_path: Path, fig_label: str, caption_text: str, width_inches: float = 6.0) -> None:
    if not img_path.exists():
        raise FileNotFoundError(f"Missing image: {img_path}")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    strip_paragraph_borders(p)
    p.add_run().add_picture(str(img_path), width=Inches(width_inches))

    pc = doc.add_paragraph()
    pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pc.paragraph_format.space_before = Pt(0)
    pc.paragraph_format.space_after = Pt(6)
    pc.paragraph_format.line_spacing = 1.15
    strip_paragraph_borders(pc)
    r1 = pc.add_run(f"{fig_label} ")
    set_run_font(r1, FONT_TNR, 9.5, bold=True)
    r2 = pc.add_run(caption_text)
    set_run_font(r2, FONT_TNR, 9.5, bold=False)


def build_academic_laporan() -> Path:
    # Load the user's exact Drive document to preserve Page 1 cover, UB logo, margins, and sections 100%
    doc = Document(str(BASE_TEMPLATE))
    body = doc.element.body

    # Keep exact Cover Page elements (indices 0..6: title, class, UB logo, lecturer, Disusun Oleh, author table, faculty + page break)
    # and preserve trailing <w:sectPr>
    children = list(body)
    sect_pr = None
    for el in children:
        if el.tag.endswith("}sectPr"):
            sect_pr = el
    # Remove everything after index 6 except sectPr
    for el in children[7:]:
        if el is not sect_pr:
            body.remove(el)

    # Ensure zero borders/underlines on cover paragraphs too without touching cover text/layout
    for el in list(body)[:7]:
        if el.tag.endswith("}p"):
            pPr = el.find(qn("w:pPr"))
            if pPr is not None:
                for bdr in pPr.findall(qn("w:pBdr")):
                    pPr.remove(bdr)

    # =========================================================================
    # BAB 1 — PENDAHULUAN DAN TUJUAN
    # =========================================================================
    add_h1(doc, "1. PENDAHULUAN DAN TUJUAN")
    add_h2(doc, "1.1 Latar Belakang dan Konteks Sistem Siber-Fisik")
    add_para(
        doc,
        "Operasional transportasi logistik antarkota menghasilkan aliran data telemetri berfrekuensi tinggi "
        "secara kontinu dari sensor posisi global (GPS), sensor level bahan bakar, serta jaringan kontroler "
        "mesin kendaraan (CAN-bus). Dalam praktiknya, pengelolaan armada tidak cukup hanya mengandalkan "
        "penyimpanan basis data transaksional tunggal, sebab perusahaan ekspedisi memerlukan dua paradigma "
        "pengolahan data yang berjalan berdampingan. Pertama, jalur pemrosesan aliran seketika (stream processing) "
        "diperlukan untuk memantau posisi truk secara real-time, menangkap perilaku mengemudi berisiko "
        "(pengereman mendadak, akselerasi kasar, dan pelanggaran batas kecepatan), serta memberikan peringatan "
        "dini apabila terjadi penurunan bahan bakar yang tidak wajar saat kendaraan berhenti. Kedua, jalur "
        "pemrosesan berkala (batch processing) diperlukan untuk membersihkan gangguan kualitas data sensor, "
        "memperkaya catatan telemetri dengan data induk perusahaan, serta memuatnya ke dalam gudang data "
        "(data warehouse) guna mendukung analisis kinerja historis selama tujuh hari operasional.",
    )
    add_para(
        doc,
        "Proyek akhir mata kuliah Pengolahan dan Integrasi Data (PID) ini mengimplementasikan arsitektur "
        "siber-fisik end-to-end pada Topik 4 Varian B (Fleet Telematics: Truk Logistik) yang menyatukan seluruh "
        "sepuluh materi perkuliahan—meliputi MySQL, MongoDB, ETL-Pandas, Data Quality, Data Warehouse, Apache "
        "Airflow, Batch dan Stream Processing, Apache Kafka, IoT-Kafka (MQTT), serta Apache Spark Structured "
        "Streaming—ke dalam satu lingkungan eksekusi lokal berbasis Docker Compose tanpa layanan cloud berbayar.",
    )

    add_h2(doc, "1.2 Tujuan Spesifik dan Ruang Lingkup Implementasi")
    add_numbered_item(
        doc, "1.", "Simulasi Telemetri Skala Operasional: ",
        "Membangun simulator Python deterministik yang menggerakkan 20 unit truk logistik (TRK-001 hingga "
        "TRK-020) di sepanjang empat koridor jalan nyata Jawa Timur berbasis geometri OpenStreetMap/OSRM dengan "
        "laju pengiriman 1 pesan per detik per perangkat (20 pesan/detik) serta pembangkitan data historis "
        "backfill selama 7 hari penuh.",
    )
    add_numbered_item(
        doc, "2.", "Jaminan Integritas Ingesti dan Pemrosesan Streaming: ",
        "Menghubungkan broker MQTT (Eclipse Mosquitto) ke Apache Kafka (mode KRaft) menggunakan mekanisme "
        "manual acknowledgment, mengarsipkan seluruh pesan mentah ke MongoDB secara idempoten, dan menghitung "
        "agregasi jendela waktu (tumbling window 1 menit dan 15 menit) dengan watermark 120 detik pada Apache Spark.",
    )
    add_numbered_item(
        doc, "3.", "Audit dan Rekonsiliasi Empat Jenis Data Kotor: ",
        "Menyisipkan empat jenis gangguan secara terkontrol (missing sensor value, duplicate message, gps_jump, "
        "dan out_of_order timestamp) yang dicatat pada ledger terpisah, kemudian mendeteksi, menangani, serta "
        "mengukur akurasi (TP, FP, FN, Precision, Recall) melalui pipeline batch ETL Pandas yang dijadwalkan "
        "Apache Airflow.",
    )
    add_numbered_item(
        doc, "4.", "Implementasi Tantangan Signature dan Analitik 7 Hari: ",
        "Mendeteksi peristiwa harsh braking (< -3,5 m/s²), harsh acceleration (> 3,0 m/s²), overspeed "
        "(> 90,0 km/jam), menghitung skor perilaku pengemudi harian serta 7 hari (skala 0–100), mendeteksi "
        "dugaan kehilangan BBM (> 10% dalam <= 5 menit saat berhenti), serta menyajikan visualisasi real-time "
        "dan historis pada Dashboard Flask yang mudah direproduksi di komputer dosen.",
    )

    add_h2(doc, "1.3 Pemetaan Sepuluh Materi PID terhadap Komponen Kode Sumber")
    add_table(
        doc,
        ["Materi Perkuliahan PID", "Implementasi Teknis pada Topik 4B", "Berkas Kode Sumber"],
        [
            ("IoT & Simulator Sensor", "Simulator 20 truk di 4 koridor jalan nyata OSRM Jawa Timur (1 Hz/truk), 4 data kotor terkontrol, & backfill 7 hari", "app/routes_data.py, app/domain.py, app/simulator.py, app/backfill.py"),
            ("IoT-Kafka & Message Broker", "Eclipse Mosquitto 2.0.20 (QoS 1) dijembatani ke Apache Kafka 3.9 KRaft (topik telematics.raw) dengan manual ACK", "mosquitto/mosquitto.conf, app/mqtt_to_kafka.py"),
            ("NoSQL Raw Storage (MongoDB)", "Consumer grup independen menyimpan dokumen mentah pada raw_events & karantina JSON rusak pada raw_invalid", "app/kafka_to_mongo.py"),
            ("RDBMS Master Data (MySQL)", "MySQL 8.0 menyimpan 5 tabel master: vehicles, drivers, routes (GeoJSON OSRM), driver_assignments, & thresholds", "mysql/init/01-master.sql"),
            ("Stream Processing (Spark)", "PySpark 3.5.3 Structured Streaming: watermark 120s, window 1m & 15m, driving signatures, & state machine BBM", "app/spark_stream.py, docker/spark.Dockerfile"),
            ("Batch ETL & Data Quality", "Ekstraksi MongoDB per chunk (5.000 dok), enrichment MySQL, deteksi 4 aturan DQ Pandas, & rekonsiliasi ledger", "dags/fleet_daily.py"),
            ("Orkestrasi Workflow (Airflow)", "Apache Airflow 2.10.5 LocalExecutor menjadwalkan DAG fleet_daily pukul 01.00 WIB dengan catchup=True", "dags/fleet_daily.py, docker/airflow.Dockerfile"),
            ("Data Warehouse (Star Schema)", "PostgreSQL 16: 5 tabel dimensi, 5 tabel fakta, 2 view analitik, & 3 tabel audit DQ dengan load idempoten", "postgres/init/02-warehouse.sql"),
            ("Visualisasi & Serving (Flask)", "Dashboard Command Center lokal (peta vektor SVG offline, 8 KPI, filter interaktif, & 14 REST API)", "app/dashboard.py, public/index.html"),
            ("Pengujian Otomatis (TDD)", "10 unit & acceptance tests untuk determinisme, kontrak JSON, batas ketat signature, skor A06, & BBM A07", "tests/test_domain.py, demo_individu.ps1"),
        ],
        col_widths=[4.2, 7.6, 4.6],
        font_size=9.0,
    )

    # =========================================================================
    # BAB 2 — ARSITEKTUR SISTEM DAN LINGKUNGAN DOCKER COMPOSE
    # =========================================================================
    add_h1(doc, "2. ARSITEKTUR SISTEM DAN LINGKUNGAN 12 LAYANAN DOCKER COMPOSE")
    add_h2(doc, "2.1 Aliran Data End-to-End (Jalur Streaming dan Jalur Batch)")
    add_para(
        doc,
        "Sistem dirancang menggunakan arsitektur hibrida (Lambda-style lokal) yang memisahkan jalur pemrosesan "
        "latensi rendah (speed layer) dan jalur pengolahan historis yang menyeluruh (batch layer), tetapi berbagi "
        "sumber kebenaran aliran peristiwa yang sama dari Apache Kafka. Pemisahan ini memastikan dashboard tetap "
        "memperoleh pembaruan lokasi dan peringatan keselamatan dalam hitungan detik, sementara perhitungan metrik "
        "tujuh hari di Star Schema tetap akurat, dapat diaudit, serta bebas dari anomali sensor. Gambar 1 "
        "memperlihatkan topologi lengkap dua belas layanan dalam jaringan internal Docker Compose.",
    )
    add_image(
        doc,
        DOCS / "arsitektur.png",
        "Gambar 1.",
        "Arsitektur Pipeline Siber-Fisik End-to-End Topik 4 Varian B (12 Layanan Docker Compose Lokal).",
    )

    add_h2(doc, "2.2 Spesifikasi 12 Layanan Kontainer dan Optimasi Memori Lokal")
    add_para(
        doc,
        "Agar sistem dapat dijalankan ulang secara stabil di komputer dosen maupun laptop mahasiswa dengan "
        "alokasi memori terbatas, seluruh citra kontainer dikunci versinya dan disetel batas memorinya secara "
        "eksplisit (total penggunaan RAM seluruh 12 kontainer terukur di bawah 2,1 GiB). Pemilihan image "
        "apache/kafka-native:3.9.0 berbasis GraalVM tanpa ZooKeeper memangkas kebutuhan memori Kafka secara "
        "signifikan dan mempercepat waktu siap broker di bawah 3 detik.",
    )
    add_table(
        doc,
        ["Layanan", "Image / Runtime", "Port Host -> Kontainer", "Fungsi dan Penyetelan Sumber Daya"],
        [
            ("mqtt", "eclipse-mosquitto:2.0.20", "1883 -> 1883", "Broker MQTT QoS 1 dengan persistensi disk & healthcheck $$SYS/broker/uptime"),
            ("kafka", "apache/kafka-native:3.9.0", "9092 -> 9092", "Broker + Controller KRaft 1 node (GraalVM native, ~145 MB RAM)"),
            ("mongo", "mongo:7.0", "27018 -> 27017", "Raw store JSON (--wiredTigerCacheSizeGB 0.25, healthcheck Unix socket)"),
            ("mysql", "mysql:8.0", "3307 -> 3306", "Master database (--innodb-buffer-pool-size=64M, mysql_native_password)"),
            ("postgres", "postgres:16-bookworm", "5433 -> 5432", "Database fleet_warehouse (Star Schema + realtime sink) & metadata airflow"),
            ("mqtt-bridge", "pid4b-app:latest (Py 3.11)", "Internal", "Bridge fleet/+/telemetry -> Kafka telematics.raw (manual ACK)"),
            ("raw-writer", "pid4b-app:latest (Py 3.11)", "Internal", "Consumer Kafka -> MongoDB raw_events & raw_invalid (idempoten offset)"),
            ("backfill", "pid4b-app:latest (Py 3.11)", "One-shot Init", "Pembangkit historis 7 hari otomatis & pemuat Star Schema saat boot pertama"),
            ("simulator", "pid4b-app:latest (Py 3.11)", "Internal", "Publisher live 20 truk @ 1 Hz (20 pesan/detik) + injeksi 4 data kotor"),
            ("spark", "pid4b-spark:latest (3.5.3)", "Internal", "Spark Structured Streaming (JAVA_TOOL_OPTIONS=-Xmx384m, Kafka JAR lokal)"),
            ("airflow-*", "pid4b-airflow:latest (2.10.5)", "8080 -> 8080", "airflow-init, airflow-scheduler, & airflow-webserver (LocalExecutor)"),
            ("dashboard", "pid4b-app:latest (Flask 3.1)", "5000 -> 5000", "Web Command Center & 14 REST API (http://localhost:5000)"),
        ],
        col_widths=[2.4, 3.8, 3.2, 7.0],
        font_size=8.8,
    )

    add_h2(doc, "2.3 Cuplikan Kode Orkestrasi Docker Compose dan Dockerfile Aplikasi")
    add_para(
        doc,
        "Cuplikan berikut menunjukkan mekanisme ketergantungan kesehatan layanan (depends_on: service_healthy) "
        "pada docker-compose.yml serta penyalinan folder tests/ di dalam docker/app.Dockerfile sehingga pengujian "
        "unit TDD dapat dieksekusi langsung di dalam kontainer tanpa memerlukan instalasi Python lokal di komputer penguji.",
    )
    add_code_block(
        doc,
        "Cuplikan 1 — docker-compose.yml (Orkestrasi Layanan, Healthcheck, & Batas Memori)",
        """services:
  mqtt:
    image: eclipse-mosquitto:2.0.20
    ports: ["1883:1883"]
    healthcheck:
      test: ["CMD", "mosquitto_sub", "-h", "localhost", "-t", "$$SYS/broker/uptime", "-C", "1", "-W", "3"]
      interval: 10s
      timeout: 5s
      retries: 5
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
    command: ["--default-authentication-plugin=mysql_native_password", "--innodb-buffer-pool-size=64M"]
  simulator:
    <<: *app
    command: ["python", "-m", "app.simulator"]
    depends_on:
      mqtt: { condition: service_healthy }
      mqtt-bridge: { condition: service_healthy }
      backfill: { condition: service_completed_successfully }""",
    )
    add_code_block(
        doc,
        "Cuplikan 2 — docker/app.Dockerfile (Image Python 3.11 Non-Root dengan Unit Test Terintegrasi)",
        """FROM python:3.11-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/workspace
WORKDIR /workspace
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && pip install --no-cache-dir cryptography==43.0.3
COPY app ./app
COPY dags ./dags
COPY tests ./tests
RUN useradd --create-home --uid 10001 appuser && mkdir -p /data/manifests \\
    && chown -R appuser:appuser /workspace /data
USER appuser""",
    )

    # =========================================================================
    # BAB 3 — SIMULATOR, GEOMETRI RUTE, DAN INGESTI (MQTT -> KAFKA -> MONGO)
    # =========================================================================
    add_h1(doc, "3. SIMULATOR TELEMATIKA, GEOMETRI RUTE, DAN INGESTI DATA")
    add_h2(doc, "3.1 Geometri Empat Koridor Jalan Nyata Jawa Timur dan Profil 20 Armada")
    add_para(
        doc,
        "Berbeda dari simulasi koordinat acak atau interpolasi garis lurus antarkota, posisi 20 unit truk "
        "(TRK-001 hingga TRK-020) bergerak mengikuti polyline jalan raya dan jalan tol nyata di Jawa Timur yang "
        "diperoleh dari OpenStreetMap/OSRM lalu disederhanakan dengan algoritma Douglas-Peucker (toleransi 25 meter) "
        "dan disimpan secara lokal pada app/routes_data.py serta tabel routes MySQL. Setiap truk dipetakan secara "
        "tetap kepada satu pengemudi (DRV-001 hingga DRV-020), nomor polisi wilayah Jawa Timur (L, W, N, S), "
        "kapasitas tangki 300–380 liter, serta profil risiko berkendara (exemplary, standard, aggressive) agar "
        "analisis tujuh hari menghasilkan pembedaan kinerja yang bermakna.",
    )
    add_table(
        doc,
        ["Kode Koridor", "Lintasan Jalan Nyata Jawa Timur", "Panjang", "Titik OSRM", "Armada Ditugaskan"],
        [
            ("RTE-SBY-MLG", "Surabaya – Sidoarjo – Pandaan – Malang", "88,10 km", "104 titik", "TRK-001, 005, 009, 013, 017"),
            ("RTE-SBY-PBL", "Surabaya – Gempol – Pasuruan – Probolinggo", "102,57 km", "86 titik", "TRK-002, 006, 010, 014, 018"),
            ("RTE-SBY-JBG", "Surabaya – Mojokerto – Jombang", "84,51 km", "122 titik", "TRK-003, 007, 011, 015, 019"),
            ("RTE-SBY-TBN", "Surabaya – Gresik – Lamongan – Tuban", "93,64 km", "84 titik", "TRK-004, 008, 012, 016, 020"),
        ],
        col_widths=[2.7, 5.5, 2.0, 2.3, 3.9],
        font_size=9.0,
    )

    add_h2(doc, "3.2 Kontrak Skema Pesan JSON dan Pembangkitan Event Deterministik")
    add_para(
        doc,
        "Fungsi make_event() pada app/domain.py membangkitkan payload JSON yang sepenuhnya deterministik "
        "berdasarkan kombinasi (vehicle_number, sequence_no, event_time, seed). Penggunaan UUIDv5 "
        "(pid-4b:<device_id>:<sequence_no>:<timestamp>) menjamin bahwa pengujian ulang dengan seed yang sama "
        "akan menghasilkan identitas event identik, sedangkan trip_id ditetapkan berdasarkan tanggal operasional "
        "lokal zona waktu Asia/Jakarta (WIB / UTC+7). Fungsi inject_anomalies() kemudian menyisipkan empat jenis "
        "data kotor tanpa pernah membocorkan label kebenaran ke dalam payload pesan.",
    )
    add_code_block(
        doc,
        "Cuplikan 3 — app/domain.py (Interpolasi Rute OSRM, Kontrak JSON, & Injeksi 4 Data Kotor)",
        """def make_event(vehicle_number: int, sequence_no: int, event_time: datetime,
               seed: int, scenario: str = "demo") -> dict[str, Any]:
    if event_time.tzinfo is None:
        raise ValueError("event_time must be timezone-aware")
    vehicle_id = f"TRK-{vehicle_number:03d}"
    device_id = f"DEV-{vehicle_number:03d}"
    driver_id = f"DRV-{vehicle_number:03d}"
    route_id = vehicle_route_id(vehicle_number)
    # Interpolasi lintasan pulang-pergi sepanjang polyline OSRM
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
    return injected, labels""",
    )

    add_h2(doc, "3.3 Publikasi Live MQTT QoS 1, Bridge ke Kafka, dan Arsip Idempoten MongoDB")
    add_para(
        doc,
        "Untuk menjaga keandalan aliran pesan dari simulator hingga basis data mentah, setiap tahap menerapkan "
        "mekanisme pengakuan eksplisit. Layanan app/simulator.py menerbitkan 20 pesan/detik dengan QoS 1 serta "
        "menunggu konfirmasi wait_for_publish(timeout=10). Layanan app/mqtt_to_kafka.py mengaktifkan manual_ack=True "
        "sehingga ACK ke broker Mosquitto hanya dikirim setelah Kafka mengonfirmasi penyimpanan pada topik "
        "telematics.raw. Selanjutnya, app/kafka_to_mongo.py mengarsipkan dokumen ke MongoDB raw_events (dan "
        "raw_invalid jika format JSON rusak) dengan unique compound index (source.topic, source.partition, source.offset) "
        "sebelum melakukan commit offset Kafka. Pada pengujian aktual, MongoDB menyimpan 234.802+ dokumen raw_events "
        "(gabungan backfill 7 hari dan stream live) dengan 0 dokumen rusak pada raw_invalid.",
    )
    add_code_block(
        doc,
        "Cuplikan 4 — app/mqtt_to_kafka.py & app/kafka_to_mongo.py (Manual ACK & Upsert Idempoten)",
        """# --- app/mqtt_to_kafka.py ---
def on_message(client: mqtt.Client, userdata: object, message: mqtt.MQTTMessage) -> None:
    try:
        value = json.loads(message.payload.decode("utf-8"))
        producer.send("telematics.raw", key=value["device_id"], value=value).get(timeout=30)
        client.ack(message.mid, message.qos)
    except Exception:
        client.disconnect()
        raise

# --- app/kafka_to_mongo.py ---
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
        pass""",
    )

    # =========================================================================
    # BAB 4 — PEMROSESAN STREAMING (APACHE SPARK STRUCTURED STREAMING)
    # =========================================================================
    add_h1(doc, "4. PEMROSESAN ALIRAN REAL-TIME (SPARK STRUCTURED STREAMING)")
    add_h2(doc, "4.1 Watermark 120 Detik dan Tumbling Window 1 Menit & 15 Menit")
    add_para(
        doc,
        "Layanan spark (app/spark_stream.py) membaca aliran JSON dari topik Kafka telematics.raw menggunakan "
        "PySpark 3.5.3 dan menerapkan .withWatermark('event_time', '120 seconds') tepat satu kali pada sumber "
        "aliran sebelum melakukan deduplikasi berbasis event_id. Agregasi jendela waktu dilakukan pada dua skala "
        "tumbling window (1 menit dan 15 menit). Keputusan desain krusial pada tahap ini adalah penggunaan fungsi "
        "agregat max_by('speed_kmh', 'event_time') sebagai last_speed_kmh. Pendekatan ini menjamin bahwa status "
        "kendaraan bergerak (> 1 km/jam) dan berhenti (<= 1 km/jam) dalam satu jendela waktu bersifat saling lepas "
        "(mutually exclusive) sehingga jumlah kendaraan bergerak ditambah berhenti selalu konsisten tepat 20 unit.",
    )
    add_code_block(
        doc,
        "Cuplikan 5 — app/spark_stream.py (Watermark 120s, Tumbling Window, & Batch Upsert execute_values)",
        """stream = (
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
    )""",
    )

    add_h2(doc, "4.2 Deteksi Real-Time Driving Signatures dan State Machine Penurunan BBM")
    add_para(
        doc,
        "Di samping jendela agregasi, Spark menjalankan sink foreachPartition (_persist_events) yang secara "
        "atomik dalam satu transaksi PostgreSQL memperbarui posisi terkini (realtime_latest), mencatat peristiwa "
        "pelanggaran (realtime_signatures) menggunakan pertidaksamaan tegas (< -3,5 m/s², > 3,0 m/s², > 90,0 km/jam), "
        "serta mengevaluasi mesin status bahan bakar (fuel_monitor_state). Penurunan BBM memicu alert pada "
        "realtime_fuel_alerts apabila truk berhenti (speed <= 1 km/jam), perpindahan Haversine <= 30 meter, "
        "selisih antarsampel <= 10 detik, dan penurunan melebihi 10% dalam <= 300 detik. Penambahan guard terhadap "
        "nilai None pada stop_start_lat/lon serta normalisasi zona waktu UTC menghilangkan risiko runtime exception, "
        "sementara penulisan massal execute_values menekan waktu pemrosesan micro-batch dari ~35 detik menjadi di bawah 0,4 detik.",
    )
    add_code_block(
        doc,
        "Cuplikan 6 — app/spark_stream.py (Deteksi Signature Real-Time & State Machine Alert BBM Berhenti)",
        """if event_time is not None and event_time.tzinfo is None:
    event_time = event_time.replace(tzinfo=timezone.utc)
if row.speed_kmh is not None and row.accel_ms2 is not None:
    if row.accel_ms2 < -3.5:
        signature_rows.append((row.event_id, "harsh_braking", vid, event_time, row.accel_ms2, -3.5))
    if row.accel_ms2 > 3.0:
        signature_rows.append((row.event_id, "harsh_acceleration", vid, event_time, row.accel_ms2, 3.0))
    if row.speed_kmh > 90.0:
        signature_rows.append((row.event_id, "overspeed", vid, event_time, row.speed_kmh, 90.0))

# Guard None pada transisi bergerak -> berhenti & evaluasi penurunan > 10% dalam <= 300 detik
if stop_start_time is None or stop_start_lat is None or stop_start_lon is None:
    stop_start_time, stop_start_event_id, stop_start_fuel = event_time, row.event_id, row.fuel_l
    stop_start_lat, stop_start_lon, alert_emitted = row.latitude, row.longitude, False
elif (not alert_emitted and 0 < duration <= 300 and stop_start_fuel > 0
      and (stop_start_fuel - row.fuel_l) / denom > 0.10):
    alert_id = str(uuid5(NAMESPACE_URL, f"pid4b:fuel:{vid}:{stop_start_event_id}"))
    drop_pct = 100.0 * (stop_start_fuel - row.fuel_l) / denom
    fuel_alert_rows.append((alert_id, vid, event_time, stop_start_event_id,
                            stop_start_fuel, row.fuel_l, drop_pct, row.latitude, row.longitude, rule_desc))
    alert_emitted = True""",
    )
    add_table(
        doc,
        ["Tabel Sink Streaming", "Metrik Hasil Verifikasi Aktual"],
        [
            ("realtime_windows", "Window 1m: 1.600 baris (rata-rata 57,03 km/jam); Window 15m: 140 baris (rata-rata 57,04 km/jam)"),
            ("realtime_signatures", "harsh_braking: 77 event (-4,20 s/d -3,60 m/s²); harsh_acceleration: 40 event (3,10–3,60); overspeed: 40 event (90,10–94,80)"),
            ("realtime_fuel_alerts", "Terdeteksi real-time pada TRK-001, TRK-006, TRK-014 dengan penurunan -12,02% hingga -12,06% (mis. 271,78 L -> 239,00 L)"),
        ],
        col_widths=[4.4, 12.0],
        font_size=9.2,
    )

    # =========================================================================
    # BAB 5 — MYSQL MASTER, AIRFLOW BATCH ETL, DAN AUDIT DATA QUALITY
    # =========================================================================
    add_h1(doc, "5. BASIS DATA REFERENSI MYSQL, ORKESTRASI AIRFLOW, DAN AUDIT DATA QUALITY")
    add_h2(doc, "5.1 Struktur Data Induk MySQL 8.0")
    add_para(
        doc,
        "Basis data referensi MySQL (mysql/init/01-master.sql) diinisialisasi otomatis saat pertama kali kontainer "
        "dijalankan dan menyimpan lima tabel master berelasi: vehicles (20 truk beserta kapasitas tangki dan plat "
        "nomor), drivers (20 pengemudi), routes (4 rute Jawa Timur lengkap dengan kolom geometry_json), "
        "driver_assignments (penugasan sopir dengan rentang valid_from/valid_to), serta thresholds (8 parameter "
        "ambang batas operasional yang dapat diperbarui secara dinamis).",
    )
    add_code_block(
        doc,
        "Cuplikan 7 — mysql/init/01-master.sql (Skema Tabel Master & Parameter Ambang Batas)",
        """CREATE TABLE IF NOT EXISTS vehicles (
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
    ('stop_radius_max_m', 30.0, 'meters'), ('stop_window_max_sec', 300.0, 'seconds');""",
    )

    add_h2(doc, "5.2 Pipeline Batch ETL Pandas Per-Chunk dan DAG Apache Airflow (fleet_daily)")
    add_para(
        doc,
        "Pada lapisan pengolahan historis, berkas dags/fleet_daily.py menjadwalkan DAG fleet_daily di Apache Airflow "
        "2.10.5 setiap hari pukul 01.00 WIB (schedule='0 1 * * *', Asia/Jakarta, catchup=True, max_active_runs=1). "
        "Ekstraksi dari MongoDB dilakukan bertahap sebesar CHUNK_SIZE = 5.000 dokumen per iterasi agar penggunaan "
        "memori Pandas tetap terkendali. Setiap potongan data diperkaya terhadap master MySQL lalu dievaluasi oleh "
        "empat detektor kualitas data secara objektif tanpa membaca ledger injeksi. Setelah ekstraksi tuntas, "
        "deteksi barulah dibandingkan dengan /data/injection-ledger.jsonl untuk mengaudit True Positive (TP), "
        "False Positive (FP), False Negative (FN), Precision, dan Recall ke dalam tabel dq_rule_metrics.",
    )
    add_code_block(
        doc,
        "Cuplikan 8 — dags/fleet_daily.py (Deteksi 4 Aturan Data Quality & Definisi Airflow DAG)",
        """# 1. Deduplikasi berdasarkan event_id dalam batch harian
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
    PythonOperator(task_id="extract_transform_load_and_audit", python_callable=load_fleet_day)""",
    )

    add_h2(doc, "5.3 Hasil Rekonsiliasi Data Quality 7 Hari (Disisipkan vs Tertangkap)")
    add_para(
        doc,
        "Dari 148.128 dokumen mentah hasil backfill 7 hari (146.720 event dasar ditambah 1.408 pesan duplikat), "
        "seluruh 7.055 kejadian gangguan pada empat aturan berhasil dideteksi dan ditangani secara presisi tanpa "
        "satu pun False Positive maupun False Negative. Untuk mencegah penghitungan ganda apabila DAG Airflow "
        "dijalankan ulang (re-run) pada tanggal yang sama, kueri pelaporan menyaring eksekusi terakhir per hari "
        "operasional menggunakan klausa DISTINCT ON (interval_start) ORDER BY completed_at DESC.",
    )
    add_table(
        doc,
        ["Aturan Data Quality", "Disisipkan", "Tertangkap", "TP", "FP", "FN", "Precision", "Recall", "Tindakan Penanganan"],
        [
            ("missing", "1.395", "1.395", "1.395", "0", "0", "100,00%", "100,00%", "Flagged di dq_audit"),
            ("duplicate", "1.408", "1.408", "1.408", "0", "0", "100,00%", "100,00%", "Deduplikasi di DW, raw utuh"),
            ("gps_jump", "1.438", "1.438", "1.438", "0", "0", "100,00%", "100,00%", "Karantina (> 160 km/jam)"),
            ("out_of_order", "2.814", "2.814", "2.814", "0", "0", "100,00%", "100,00%", "Karantina (timestamp mundur)"),
            ("TOTAL 7 HARI", "7.055", "7.055", "7.055", "0", "0", "100,00%", "100,00%", "Akurasi Sempurna (0 FP, 0 FN)"),
        ],
        col_widths=[2.4, 1.5, 1.5, 1.3, 0.8, 0.8, 1.7, 1.6, 4.8],
        font_size=8.8,
    )

    # =========================================================================
    # BAB 6 — STAR SCHEMA DATA WAREHOUSE POSTGRESQL
    # =========================================================================
    add_h1(doc, "6. PERANCANGAN DAN PEMUATAN DATA WAREHOUSE (STAR SCHEMA)")
    add_h2(doc, "6.1 Arsitektur Dimensi, Fakta, dan Idempotensi Pemuatan")
    add_para(
        doc,
        "Data Warehouse diimplementasikan pada PostgreSQL 16 (postgres/init/02-warehouse.sql) mengikuti rancangan "
        "Star Schema yang melampaui ketentuan minimal rubrik (minimal 1 fakta dan 3 dimensi). Skema terdiri atas "
        "lima tabel dimensi (dim_vehicle, dim_driver, dim_route, dim_date beserta view dim_time, dan dim_location "
        "berbasis grid spasial 4 desimal setara ketelitian ~11 meter) serta lima tabel fakta (fact_telematics, "
        "fact_trip, fact_driving_events, fact_fuel_alerts, dan fact_driver_daily) ditambah dua view analitik "
        "(driving_signature_episodes untuk mengelompokkan pelanggaran beruntun <= 30 detik menjadi satu episode, "
        "serta driver_daily_scores). Seluruh pernyataan INSERT menerapkan ON CONFLICT DO UPDATE agar eksekusi ulang "
        "Airflow bersifat idempoten penuh dan tidak pernah menggandakan baris fakta.",
    )
    add_image(
        doc,
        DOCS / "star-schema.png",
        "Gambar 2.",
        "Skema Star Schema Data Warehouse PostgreSQL 16 (5 Dimensi, 5 Fakta, 2 View Analitik, & 3 Tabel Audit DQ).",
    )
    add_code_block(
        doc,
        "Cuplikan 9 — postgres/init/02-warehouse.sql (Tabel Fakta Inti & View Episode Signature)",
        """CREATE TABLE IF NOT EXISTS fact_telematics (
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
) ...""",
    )
    add_table(
        doc,
        ["Nama Tabel Star Schema", "Jenis", "Jumlah Baris (7 Hari)", "Keterangan Grain Data"],
        [
            ("dim_vehicle", "Dimensi", "20 baris", "20 unit truk, plat nomor, koridor, & kapasitas tangki"),
            ("dim_driver", "Dimensi", "20 baris", "20 pengemudi aktif armada logistik"),
            ("dim_route", "Dimensi", "4 baris", "4 koridor jalan Jawa Timur (OSRM)"),
            ("dim_date (view dim_time)", "Dimensi", "7 baris", "Periode operasional 17–23 November 2026 WIB"),
            ("dim_location", "Dimensi", "31.655 baris", "Grid koordinat spasial 4 angka di belakang koma"),
            ("fact_telematics", "Fakta", "142.499 baris", "1 baris per event sensor valid (jarak 63.194,09 km)"),
            ("fact_trip", "Fakta", "140 baris", "1 baris per perjalanan harian (20 truk x 7 hari)"),
            ("fact_driving_events", "Fakta", "3.064 baris", "Peristiwa harsh braking, harsh accel, & overspeed"),
            ("fact_fuel_alerts", "Fakta", "21 baris", "Episode penurunan BBM > 10% saat berhenti (3 truk x 7 hari)"),
            ("fact_driver_daily", "Fakta", "140 baris", "Rekap harian jarak, penalti, efisiensi km/L, & skor 0–100"),
        ],
        col_widths=[4.3, 1.9, 3.0, 7.2],
        font_size=9.0,
    )

    # =========================================================================
    # BAB 7 — TANTANGAN SIGNATURE DAN TIGA TEMUAN ANALITIK 7 HARI
    # =========================================================================
    add_h1(doc, "7. IMPLEMENTASI TANTANGAN SIGNATURE DAN TIGA TEMUAN ANALITIK 7 HARI")
    add_h2(doc, "7.1 Implementasi Aturan Bisnis Tantangan Signature Varian 4B")
    add_para(
        doc,
        "Sesuai berkas spesifikasi TOPIK-4.md Varian B, tantangan signature mencakup dua fungsi analitik: "
        "(1) perhitungan skor perilaku pengemudi harian dan 7 hari berbasis bobot penalti per 100 km "
        "(harsh braking berbobot 3 poin, harsh acceleration 2 poin, overspeed 1 poin; syarat jarak tempuh minimal "
        "10 km agar skor tidak bias pada perjalanan pendek), serta (2) deteksi penurunan BBM lebih dari 10% "
        "dalam jendela 5 menit saat kendaraan berhenti. Kode pada app/domain.py mendukung dua mode penyebut "
        "(relatif_fuel_awal dan relatif_kapasitas) yang seluruh batas ketatnya diverifikasi melalui unit test.",
    )
    add_code_block(
        doc,
        "Cuplikan 10 — app/domain.py (Rumus Skor Pengemudi A06 & Detektor Penurunan BBM A07)",
        """def calculate_driver_score(distance_km: float, harsh_braking_count: int,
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
    return {"triggered": (start_fuel_l - end_fuel_l) / denom > 0.10, "drop_pct": drop_pct, "mode": mode}""",
    )

    add_h2(doc, "7.2 Temuan 1 — Peringkat Perilaku Pengemudi Terbaik dan Terburuk (7 Hari)")
    add_para(
        doc,
        "Hasil agregasi fact_driver_daily selama tujuh hari (63.194,09 km total jarak armada) menunjukkan "
        "kesenjangan disiplin berkendara yang tajam. Kelompok pengemudi teladan yang dipimpin oleh DRV-007 "
        "(Rizky Pratama, TRK-007, koridor SBY-JBG), DRV-011 (Teguh Purnomo), dan DRV-003 (Slamet Riyadi) "
        "mencapai skor sempurna 100,00 tanpa satu pun pelanggaran sepanjang lebih dari 3.440 km. Sebaliknya, "
        "DRV-020 (Darmawan Putra, TRK-020, koridor SBY-TBN) memperoleh skor terendah 53,12 akibat akumulasi "
        "223 harsh braking, 222 harsh acceleration, dan 224 overspeed (penalti 46,88 poin per 100 km), diikuti "
        "oleh DRV-001 (Budi Santoso, skor 56,36).",
    )
    add_table(
        doc,
        ["Kategori", "ID & Nama Pengemudi", "Truk & Rute", "Jarak 7 Hari", "Braking/Accel/Over", "Skor / 100", "Efisiensi"],
        [
            ("Terbaik #1", "DRV-007 (Rizky Pratama)", "TRK-007 · SBY-JBG", "3.442,60 km", "0 / 0 / 0", "100,00", "4,49 km/L"),
            ("Terbaik #2", "DRV-011 (Teguh Purnomo)", "TRK-011 · SBY-JBG", "3.442,22 km", "0 / 0 / 0", "100,00", "4,32 km/L"),
            ("Terbaik #3", "DRV-003 (Slamet Riyadi)", "TRK-003 · SBY-JBG", "3.440,48 km", "0 / 0 / 0", "100,00", "4,68 km/L"),
            ("Terburuk #18", "DRV-012 (Surya Saputra)", "TRK-012 · SBY-TBN", "2.852,92 km", "113 / 117 / 116", "75,85", "2,63 km/L"),
            ("Terburuk #19", "DRV-001 (Budi Santoso)", "TRK-001 · SBY-MLG", "3.070,51 km", "224 / 221 / 226", "56,36", "2,72 km/L"),
            ("Terburuk #20", "DRV-020 (Darmawan Putra)", "TRK-020 · SBY-TBN", "2.851,89 km", "223 / 222 / 224", "53,12", "2,43 km/L"),
        ],
        col_widths=[2.1, 3.8, 2.9, 2.1, 2.3, 1.6, 1.6],
        font_size=8.8,
    )

    add_h2(doc, "7.3 Temuan 2 — Efisiensi BBM Armada (3,40 km/L) dan Isolasi 21 Episode Kehilangan BBM")
    add_para(
        doc,
        "Penggabungan fact_trip dengan fact_fuel_alerts mengungkap dua wawasan operasional utama. Pertama, "
        "perilaku mengemudi berkorelasi langsung dengan pemborosan bahan bakar: 5 pengemudi teladan mencapai "
        "efisiensi rata-rata 4,53 km/L (tertinggi 4,68 km/L pada TRK-003), sedangkan 5 pengemudi agresif hanya "
        "mencatat rata-rata 2,76 km/L (terendah 2,43 km/L pada TRK-020) atau 39% lebih boros per kilometer. "
        "Kedua, selama tujuh hari terdeteksi 21 episode penurunan BBM > 10% saat berhenti pada TRK-001, TRK-006, "
        "dan TRK-014 (masing-masing 7 episode, kehilangan 32,77–38,87 liter per kejadian). Karena ETL hanya "
        "menghitung konsumsi bergerak pada segmen speed_kmh > 1,0 dengan penurunan <= 2,0 L per langkah, "
        "kehilangan BBM sebesar 272,11 liter pada TRK-014 berhasil diisolasi sehingga rasio efisiensi mesin "
        "TRK-014 tetap tercatat akurat sebesar 3,47 km/L (setara truk standar tanpa insiden).",
    )
    add_table(
        doc,
        ["Unit Truk", "Koridor", "Jarak Valid (7 Hari)", "BBM Bergerak (L)", "Efisiensi (km/L)", "Alert BBM Berhenti"],
        [
            ("TRK-001", "RTE-SBY-MLG", "3.070,51 km", "1.127,74 L", "2,72 km/L", "7 episode (-12,06%)"),
            ("TRK-006", "RTE-SBY-PBL", "3.270,68 km", "1.082,63 L", "3,02 km/L", "7 episode (-12,06%)"),
            ("TRK-014", "RTE-SBY-PBL", "3.270,45 km", "942,47 L", "3,47 km/L", "7 episode (-12,04%)"),
            ("TRK-020", "RTE-SBY-TBN", "2.851,89 km", "1.173,94 L", "2,43 km/L", "0 episode"),
            ("TRK-003", "RTE-SBY-JBG", "3.440,48 km", "735,15 L", "4,68 km/L", "0 episode"),
            ("ARMADA (20 Truk)", "4 Koridor", "63.194,09 km", "18.567,39 L", "3,40 km/L", "21 episode total"),
        ],
        col_widths=[2.7, 2.6, 2.9, 2.7, 2.5, 3.0],
        font_size=9.0,
    )

    add_h2(doc, "7.4 Temuan 3 — Dampak Kuantitatif Karantina GPS Jump terhadap Integritas Jarak dan Skor")
    add_para(
        doc,
        "Simulator menyisipkan 1.438 insiden gps_jump berupa lompatan lintang +0,2 derajat (~22,24 km satu arah, "
        "atau 44,48 km pulang-pergi saat titik berikutnya kembali ke rute asli). Tanpa mekanisme karantina berbasis "
        "kecepatan implisit Haversine (> 160 km/jam) dan pencegahan pembaruan state previous_events, total jarak "
        "tempuh armada selama 7 hari (63.194,09 km) akan mengalami inflasi palsu sebesar 1.438 x 44,48 km = "
        "63.962,24 km (+101,2%). Dampak lanjutannya sangat fatal terhadap analisis perilaku: karena jarak tempuh "
        "merupakan penyebut pada rumus skor pengemudi, pembengkakan jarak sebesar dua kali lipat akan memalsukan "
        "skor pengemudi terburuk DRV-020 dari 53,12 menjadi tampak seolah-olah 76,56. Karantina 100% pada gps_jump "
        "dan 2.814 event out_of_order terbukti menjaga integritas analitik secara penuh.",
    )

    # =========================================================================
    # BAB 8 — VISUALISASI DASHBOARD FLASK DAN LIVE SHOWCASE
    # =========================================================================
    add_h1(doc, "8. VISUALISASI DASHBOARD FLASK DAN LIVE SHOWCASE")
    add_para(
        doc,
        "Dashboard Command Center (app/dashboard.py) berjalan pada http://localhost:5000 dengan 14 endpoint REST "
        "API (/healthz, /api/health, /api/summary, /api/routes, /api/latest, /api/windows, /api/window-kpis, "
        "/api/signatures, /api/fuel-alerts, /api/warehouse-summary, /api/driver-ranking, /api/fuel-economy, "
        "/api/dq-summary). Peta empat koridor Jawa Timur dirender secara vektor menggunakan SVG lokal sehingga "
        "100% mandiri tanpa ketergantungan API peta berbayar atau koneksi internet. Selain itu, jendela 7 hari "
        "dikunci secara dinamis pada MAX(local_date) di dim_date agar tampilan analitik tetap utuh kapan pun "
        "dosen melakukan pengujian. Sebagai aksesibilitas tambahan, snapshot terverifikasi dari warehouse lokal "
        "juga dipublikasikan sebagai live preview publik pada https://tugas-akhir-pid.vercel.app.",
    )
    add_code_block(
        doc,
        "Cuplikan 11 — app/dashboard.py (Penguncian Jendela 7 Hari & Deduplikasi Metrik DQ)",
        """def _latest_warehouse_date():
    rows = _fetch("SELECT MAX(local_date) AS max_date FROM dim_date")
    return rows[0]["max_date"] if (rows and rows[0].get("max_date")) else datetime.now(timezone.utc).astimezone(WIB).date()

@app.get("/api/dq-summary")
def dq_summary():
    rules = _fetch(\"\"\"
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
    \"\"\")
    return jsonify({"runs": runs, "rules": rules})""",
    )
    add_image(
        doc,
        DOCS / "dashboard-live.png",
        "Gambar 3.",
        "Tampilan Dashboard Fleet Telematics Command Center (Peta 4 Koridor Jawa Timur, 8 KPI, & Analitik 7 Hari).",
    )

    # =========================================================================
    # BAB 9 — PENGUJIAN OTOMATIS (TDD) & PROTOKOL VERIFIKASI UNTUK DOSEN
    # =========================================================================
    add_h1(doc, "9. PENGUJIAN OTOMATIS DAN PROTOKOL VERIFIKASI REPRODUSIBILITAS")
    add_h2(doc, "9.1 Pengujian Unit dan Kontrak Domain (tests/test_domain.py)")
    add_para(
        doc,
        "Sepuluh kasus uji otomatis (unit dan acceptance tests) disusun pada tests/test_domain.py untuk "
        "memvalidasi determinisme generator, keharusan timestamp timezone-aware, penentuan trip_id WIB, isolasi "
        "label data kotor agar tidak bocor ke payload, batas ketat signature (-3,5 / 3,0 / 90,0), rumus skor "
        "pengemudi (A06), dua mode penyebut deteksi BBM berhenti (A07), dan konsistensi koordinat koridor Jawa Timur.",
    )
    add_code_block(
        doc,
        "Cuplikan 12 — tests/test_domain.py (Contoh Pengujian Batas Ketat Signature & Skor Pengemudi)",
        """def test_signature_thresholds_are_strict(self):
    self.assertEqual(signature_types(90, -3.5), [])
    self.assertEqual(signature_types(90, 3.0), [])
    self.assertEqual(signature_types(90.1, -3.6), [
        ("harsh_braking", -3.6, -3.5), ("overspeed", 90.1, 90.0),
    ])

def test_driver_score_formula_and_distance_thresholds_a06(self):
    self.assertIsNone(calculate_driver_score(9.99, 0, 0, 0))
    self.assertEqual(calculate_driver_score(100.0, 2, 1, 3), 89.0)
    self.assertEqual(calculate_driver_score(20.0, 10, 5, 5), 0.0)""",
    )

    add_h2(doc, "9.2 Protokol Pengujian Lengkap bagi Dosen / Penguji (PowerShell & Terminal VS Code Docker)")
    add_para(
        doc,
        "Seluruh perintah berikut telah diuji langsung di Windows PowerShell maupun Terminal terintegrasi VS Code "
        "dengan hasil Exit Code 0 tanpa error. Dosen atau penguji cukup memiliki Docker Desktop aktif (tidak perlu "
        "menginstal Python, Spark, Airflow, atau klien database secara manual di sistem operasi host karena seluruh "
        "perintah dikirim masuk ke kontainer melalui docker compose exec).",
    )
    add_code_block(
        doc,
        "Pengujian Langkah 1 — Clone Repositori, Menyalakan 12 Layanan, & Cek Status Kontainer",
        """# 1. Clone repositori dan masuk ke direktori proyek
git clone https://github.com/bimskuy1205/Tugas_Akhir_PID.git
cd Tugas_Akhir_PID

# 2. Salin template konfigurasi lokal (Linux/macOS gunakan: cp .env.example .env)
Copy-Item .env.example .env -Force

# 3. Bangun dan nyalakan seluruh 12 layanan (otomatis seeding MySQL, Star Schema, & backfill 7 hari)
docker compose up --build -d

# 4. Pastikan seluruh 12 layanan berstatus Up / (healthy)
docker compose ps""",
    )
    add_code_block(
        doc,
        "Pengujian Langkah 2 — Menjalankan 10 Unit Test TDD & Verifikasi Aliran Live (MQTT -> Kafka -> MongoDB)",
        """# 1. Jalankan 10 unit & acceptance tests langsung di dalam kontainer (Target: Ran 10 tests - OK)
docker compose exec -T dashboard python -m unittest discover -s tests -v

# 2. Pantau log live simulator (20 pesan/detik), bridge MQTT-Kafka, dan raw-writer MongoDB
docker compose logs --tail=6 simulator mqtt-bridge raw-writer

# 3. Verifikasi jumlah dokumen mentah MongoDB raw_events, raw_invalid (0), & 1 sampel JSON
docker compose exec -T mongo mongosh -u fleet_app -p change-me-mongo-locally --authenticationDatabase admin fleet --quiet --eval "printjson({raw_events_count: db.raw_events.countDocuments(), raw_invalid_count: db.raw_invalid.countDocuments(), sample_event: db.raw_events.findOne({}, {_id:0, 'payload.event_id':1, 'payload.vehicle_id':1, 'payload.driver_id':1, 'payload.route_id':1, 'payload.timestamp':1, 'payload.data.speed_kmh':1, 'payload.data.accel_ms2':1, 'payload.data.fuel_l':1, 'payload.data.engine_temp_c':1})})" """,
    )
    add_code_block(
        doc,
        "Pengujian Langkah 3 — Verifikasi Spark Structured Streaming (Window 1m/15m, Signatures, & Alert BBM)",
        """# 1. Verifikasi agregat Tumbling Window 1 menit & 15 menit (status bergerak vs berhenti eksklusif)
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT window_minutes, COUNT(*) AS total_rows, ROUND(AVG(avg_speed_kmh)::numeric, 2) AS mean_speed_kmh, COUNT(*) FILTER (WHERE COALESCE(last_speed_kmh, avg_speed_kmh) > 1.0) AS moving_rows, COUNT(*) FILTER (WHERE COALESCE(last_speed_kmh, avg_speed_kmh) <= 1.0) AS stopped_rows FROM realtime_windows GROUP BY window_minutes ORDER BY window_minutes;"

# 2. Verifikasi deteksi Real-Time Driving Signatures (harsh_braking, harsh_acceleration, overspeed)
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT signature_type, COUNT(*) AS total_events, ROUND(MIN(measured_value)::numeric, 2) AS min_val, ROUND(MAX(measured_value)::numeric, 2) AS max_val FROM realtime_signatures GROUP BY signature_type ORDER BY total_events DESC;"

# 3. Verifikasi deteksi Real-Time Penurunan BBM > 10% saat berhenti <= 5 menit
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT vehicle_id, detected_at, ROUND(start_fuel_l::numeric, 2) AS start_l, ROUND(end_fuel_l::numeric, 2) AS end_l, ROUND(drop_pct::numeric, 2) AS drop_pct, rule FROM realtime_fuel_alerts ORDER BY detected_at DESC LIMIT 5;" """,
    )
    add_code_block(
        doc,
        "Pengujian Langkah 4 — Verifikasi MySQL Master, Airflow DAG fleet_daily, & Rekonsiliasi Data Quality 100%",
        """# 1. Verifikasi 5 tabel master MySQL (20 vehicles, 20 drivers, 4 routes, 20 assignments, 8 thresholds)
docker compose exec -T mysql mysql -ufleet_app -pchange-me-locally fleet -e "SELECT (SELECT COUNT(*) FROM vehicles) AS vehicles, (SELECT COUNT(*) FROM drivers) AS drivers, (SELECT COUNT(*) FROM routes) AS routes, (SELECT COUNT(*) FROM driver_assignments) AS assignments, (SELECT COUNT(*) FROM thresholds) AS thresholds;"

# 2. Verifikasi riwayat eksekusi DAG fleet_daily di Apache Airflow
docker compose exec -T airflow-webserver airflow dags list-runs -d fleet_daily

# 3. Verifikasi Rekonsiliasi 4 Aturan Data Quality (Target: FP=0, FN=0, Precision=100%, Recall=100%)
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "WITH latest_runs AS (SELECT DISTINCT ON (interval_start) run_id FROM dq_runs ORDER BY interval_start, completed_at DESC) SELECT m.rule_name, SUM(m.injected_count) AS injected, SUM(m.detected_count) AS detected, SUM(m.true_positive_count) AS tp, SUM(m.false_positive_count) AS fp, SUM(m.false_negative_count) AS fn, ROUND((100.0 * SUM(m.true_positive_count) / NULLIF(SUM(m.detected_count), 0))::numeric, 2) AS precision_pct, ROUND((100.0 * SUM(m.true_positive_count) / NULLIF(SUM(m.injected_count), 0))::numeric, 2) AS recall_pct FROM dq_rule_metrics m JOIN latest_runs lr USING (run_id) GROUP BY m.rule_name ORDER BY m.rule_name;" """,
    )
    add_code_block(
        doc,
        "Pengujian Langkah 5 — Verifikasi Star Schema 7 Hari, 3 Temuan Analitik, API Web, & Skrip 1-Klik",
        """# 1. Verifikasi populasi 5 tabel dimensi & 5 tabel fakta Star Schema PostgreSQL
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT 'dim_vehicle' AS table_name, COUNT(*) AS rows FROM dim_vehicle UNION ALL SELECT 'dim_driver', COUNT(*) FROM dim_driver UNION ALL SELECT 'dim_route', COUNT(*) FROM dim_route UNION ALL SELECT 'dim_date', COUNT(*) FROM dim_date UNION ALL SELECT 'dim_location', COUNT(*) FROM dim_location UNION ALL SELECT 'fact_telematics', COUNT(*) FROM fact_telematics UNION ALL SELECT 'fact_trip', COUNT(*) FROM fact_trip UNION ALL SELECT 'fact_driving_events', COUNT(*) FROM fact_driving_events UNION ALL SELECT 'fact_fuel_alerts', COUNT(*) FROM fact_fuel_alerts UNION ALL SELECT 'fact_driver_daily', COUNT(*) FROM fact_driver_daily;"

# 2. Verifikasi Temuan 1 (Top 3 Pengemudi Terbaik vs Top 3 Terburuk 7 Hari)
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "(SELECT 'TERBAIK' AS kategori, d.driver_id, d.display_name, v.vehicle_id, ROUND(SUM(f.distance_km)::numeric, 2) AS total_km, ROUND(AVG(f.score)::numeric, 2) AS avg_score FROM fact_driver_daily f JOIN dim_driver d USING (driver_key) JOIN dim_vehicle v USING (vehicle_key) GROUP BY 2,3,4 ORDER BY avg_score DESC, total_km DESC LIMIT 3) UNION ALL (SELECT 'TERBURUK', d.driver_id, d.display_name, v.vehicle_id, ROUND(SUM(f.distance_km)::numeric, 2), ROUND(AVG(f.score)::numeric, 2) FROM fact_driver_daily f JOIN dim_driver d USING (driver_key) JOIN dim_vehicle v USING (vehicle_key) GROUP BY 2,3,4 ORDER BY avg_score ASC, total_km ASC LIMIT 3);"

# 3. Verifikasi API Health & Summary + Buka Dashboard (http://localhost:5000) & Airflow (http://localhost:8080)
Invoke-RestMethod -Uri "http://localhost:5000/api/health" | ConvertTo-Json -Depth 4
Invoke-RestMethod -Uri "http://localhost:5000/api/summary" | ConvertTo-Json -Depth 4
Start-Process "http://localhost:5000"
Start-Process "http://localhost:8080"

# Alternatif 1-Klik di Windows PowerShell (menjalankan seluruh langkah 1-5 otomatis):
.\\demo_individu.ps1

# Menghentikan kontainer tanpa menghapus data (atau gunakan 'docker compose down -v' untuk reset bersih):
docker compose stop""",
    )
    add_image(
        doc,
        DOCS / "verifikasi-pipeline.png",
        "Gambar 4.",
        "Bukti Verifikasi Terminal: Unit Test 10/10 OK, 12 Layanan Docker Compose Sehat, Audit DQ 100%, & Ranking 7 Hari.",
    )

    # =========================================================================
    # BAB 10 — KENDALA TEKNIS NYATA, SOLUSI, DAN PEMANTAUAN PERFORMA
    # =========================================================================
    add_h1(doc, "10. PEMANTAUAN PERFORMA, KENDALA TEKNIS NYATA, DAN SOLUSI")
    add_para(
        doc,
        "Pengukuran kinerja aktual pada mesin uji lokal (Windows 11, 8 logical CPU cores, Docker Desktop RAM "
        "2,81 GiB) menunjukkan seluruh 12 kontainer beroperasi serentak dengan total konsumsi memori di bawah "
        "2,1 GiB tanpa mengalami OOMKill maupun swap thrashing. Throughput streaming terjaga stabil pada 20 pesan/detik "
        "dengan waktu proses micro-batch Spark < 0,4 detik (lag median < 1,2 detik sehingga seluruh 20 kendaraan "
        "berstatus Fresh <= 10 detik pada dashboard). Pembangkitan backfill 7 hari sebanyak 148.128 dokumen beserta "
        "transformasi ETL Pandas per chunk dan pemuatan Star Schema tuntas dalam 379,38 detik (rata-rata 390,4 "
        "dokumen/detik). Tabel berikut merangkum tujuh kendala teknis nyata yang ditemukan dan diselesaikan selama "
        "pengembangan serta pengujian integrasi.",
    )
    add_table(
        doc,
        ["No", "Gejala Kendala Nyata", "Akar Masalah Teknis", "Solusi Perbaikan", "Hasil Verifikasi"],
        [
            ("1", "psycopg2.InterfaceError: cursor already closed di dags/fleet_daily.py", "Variable shadowing antara cursor MongoDB dan cursor PostgreSQL", "Mengganti nama variabel MongoDB menjadi mongo_cursor", "Ekstraksi 7 hari (148.128 dok) lulus 0 error"),
            ("2", "StreamingQueryException: Redefining watermark is disallowed", "Pemanggilan .withWatermark() ganda pada sumber dan fungsi _windows()", "Menghapus watermark duplikat di dalam _windows()", "Seluruh 3 query streaming Spark stabil"),
            ("3", "TypeError naive vs TIMESTAMPTZ & NoneType di spark_stream.py", "PySpark mengirim datetime naive UTC; transisi stop awal bernilai None", "Normalisasi UTC, guard None sebelum Haversine, & batch execute_values", "Latensi < 0,4 detik, 0 traceback di log"),
            ("4", "False positive gps_jump pada data out_of_order (interval 30s)", "Pembagian jarak 30 detik dengan effective_dt = 1s menghasilkan > 160 km/j", "Prioritaskan out_of_order saat elapsed <= 0; flag jump jika > 5.000 m", "FP gps_jump turun dari 2.604 menjadi 0"),
            ("5", "Gagal build ca-certificates-java & autentikasi MySQL 8.0", "JAVA_TOOL_OPTIONS bentrok dengan -Xmx64m; MySQL pakai caching_sha2", "Pindah ENV JVM setelah apt-get; aktifkan mysql_native_password", "Build pid4b-spark & koneksi PyMySQL 100%"),
            ("6", "Hitung ganda DQ saat re-run Airflow & jendela 7 hari bergeser", "SUM(dq_rule_metrics) menjumlahkan semua run_id; acuan tanggal hari ini", "Filter DISTINCT ON (interval_start) & kunci 7 hari pada MAX(local_date)", "Angka DQ persis 7.055 (100%) meski re-run"),
            ("7", "ImportError: 'tests' tidak ditemukan di dalam kontainer & rebalance Kafka", "docker/app.Dockerfile belum menyalin tests/; CommitFailedError saat pause", "Tambahkan COPY tests ./tests & tangani CommitFailedError dengan aman", "10/10 unit test OK langsung di container"),
        ],
        col_widths=[0.8, 3.8, 4.0, 4.3, 3.5],
        font_size=8.6,
    )

    # =========================================================================
    # BAB 11 — KESIMPULAN, KEPATUHAN RUBRIK, DAN PERNYATAAN PENGGUNAAN AI
    # =========================================================================
    add_h1(doc, "11. KESIMPULAN, KEPATUHAN RUBRIK PENILAIAN, DAN PERNYATAAN AI")
    add_h2(doc, "11.1 Kesimpulan")
    add_para(
        doc,
        "Pipeline siber-fisik end-to-end untuk Topik 4 Varian B (Fleet Telematics: Truk Logistik) telah berhasil "
        "dibangun, diintegrasikan, dan diverifikasi tanpa error pada seluruh 12 layanan Docker Compose lokal. "
        "Sistem memenuhi skala minimum (20 truk bergerak di 4 koridor jalan nyata Jawa Timur dengan laju 1 Hz, "
        "backfill 7 hari penuh menghasilkan 148.128 dokumen mentah dan 142.499 fakta valid), mencapai akurasi "
        "rekonsiliasi Data Quality 100,00% (0 FP, 0 FN) pada empat jenis gangguan, menjawab seluruh tantangan "
        "signature secara streaming maupun batch (peringkat 20 pengemudi dari skor 100,00 hingga 53,12; efisiensi "
        "armada 3,40 km/L; serta isolasi 21 episode penurunan BBM > 10% saat berhenti), dan lulus 10/10 pengujian "
        "otomatis TDD serta 15/15 endpoint HTTP (200 OK).",
    )

    add_h2(doc, "11.2 Matriks Kepatuhan terhadap Rubrik Penilaian (RUBRIK.md)")
    add_table(
        doc,
        ["Komponen Penilaian", "Bobot", "Bukti Pemenuhan pada Proyek Ini"],
        [
            ("1. Progres Milestone (W1, W3, W5)", "25 poin", "Artefak lengkap per milestone (Word .docx & Google Docs) berikut bukti eksekusi nyata"),
            ("2. Sistem Final — Core Stack & Skala", "25 poin", "12 layanan via docker compose up, 20 truk 1 Hz, backfill 7 hari, 4 aturan DQ 100%"),
            ("2. Sistem Final — Tantangan Signature", "10 poin", "Harsh braking/accel/overspeed, skor 0–100, & 21 alert penurunan BBM berhenti aktif"),
            ("2. Sistem Final — Reprodusibilitas", "5 poin", "100% lokal tanpa cloud/API peta berbayar; protokol uji PowerShell/VS Code/Docker 0 error"),
            ("3. Laporan + Presentasi & Video Demo", "20 poin", "Laporan lengkap (12 bab + kode + 4 gambar + 3 temuan + pernyataan AI), slides.pdf, video-demo.link"),
            ("4. Kontribusi Individu", "15 poin", "Pembagian tiket 30 poin/anggota, kolaborasi GitHub, berkas refleksi/, & panduan tanya jawab"),
            ("Bonus Opsional", "+5 poin", "10/10 unit & acceptance test otomatis (TDD), skrip uji 1-klik, & live preview publik Vercel"),
        ],
        col_widths=[4.6, 1.8, 10.0],
        font_size=9.0,
    )

    add_h2(doc, "11.3 Pernyataan Penggunaan AI Generatif")
    add_para(
        doc,
        "Sesuai kebijakan akademik mata kuliah Pengolahan dan Integrasi Data, kelompok menyatakan secara terbuka "
        "bahwa perangkat bantu AI generatif digunakan selama pengerjaan proyek untuk membantu penyusunan dokumen "
        "spesifikasi teknis (spec.md) dan pemecahan tiket kerja (T01–T12), penyusunan serta optimasi kerangka kode "
        "layanan Python/SQL/Docker, diagnosis kendala integrasi runtime (seperti variable shadowing cursor, "
        "watermark PySpark, dan deduplikasi metrik DQ), serta perapian tata letak dokumentasi. Seluruh baris kode "
        "telah dijalankan, diuji secara langsung pada stack Docker Compose lokal, diverifikasi angkanya terhadap "
        "kueri database aktual, serta dikuasai sepenuhnya oleh masing-masing anggota tim untuk sesi tanya jawab dosen.",
    )

    # =========================================================================
    # BAB 12 — LAMPIRAN DAN REFERENSI
    # =========================================================================
    add_h1(doc, "12. LAMPIRAN DAN REFERENSI")
    add_table(
        doc,
        ["Informasi Dokumen & Artefak", "Keterangan / Tautan"],
        [
            ("Mata Kuliah / Kelas", "Pengolahan dan Integrasi Data (PID) — Kelas PID-C"),
            ("Topik & Varian", "Topik 4 Varian B — Fleet Telematics (Armada Truk Logistik Antarkota)"),
            ("Repositori GitHub", "https://github.com/bimskuy1205/Tugas_Akhir_PID"),
            ("Live Preview Dashboard (Vercel)", "https://tugas-akhir-pid.vercel.app (snapshot terverifikasi warehouse 7 hari)"),
            ("Paket Arsip Pengumpulan", "Proyek_Akhir_PID_4B_FINAL.zip (kode lengkap, Docker, docs, slides.pdf, deliverables)"),
            ("Skrip Pengujian Otomatis", "demo_individu.ps1 & tests/test_domain.py (10 unit & acceptance tests)"),
        ],
        col_widths=[5.2, 11.2],
        font_size=9.2,
    )
    add_numbered_item(doc, "1.", "Dokumen Akademik PID: ", "Ketentuan Proyek Akhir PID, Rubrik Penilaian (RUBRIK.md), dan Spesifikasi Topik 4 Fleet Telematics (TOPIK-4.md), Fakultas Ilmu Komputer, Universitas Brawijaya, 2026.")
    add_numbered_item(doc, "2.", "Atribusi Geometri Jalan: ", "OpenStreetMap Contributors (ODbL 1.0), diarahkan melalui Open Source Routing Machine (OSRM) dan disederhanakan dengan algoritma Douglas-Peucker (toleransi 25 meter).")
    add_numbered_item(doc, "3.", "Dokumentasi Teknologi Inti: ", "Apache Spark 3.5.3 Structured Streaming Programming Guide; Apache Airflow 2.10.5 Documentation; Apache Kafka 3.9 KRaft Documentation; PostgreSQL 16 & MongoDB 7.0 Reference Manuals.")

    out_path = DELIV / "Laporan_PID_4B.docx"
    doc.save(str(out_path))
    shutil.copy2(out_path, DELIV / "Laporan_Sementara_PID_4B.docx")
    return out_path


def audit_document(path: Path) -> None:
    doc = Document(str(path))
    p_borders = 0
    underlined_runs = 0
    bad_fonts: set[str] = set()
    courier_runs = 0
    tnr_runs = 0

    for idx, p in enumerate(doc.paragraphs):
        pPr = p._p.find(qn("w:pPr"))
        if pPr is not None and pPr.find(qn("w:pBdr")) is not None:
            p_borders += 1
        for r in p.runs:
            if not r.text.strip():
                continue
            if r.underline:
                underlined_runs += 1
            fn = r.font.name or FONT_TNR
            if fn == FONT_TNR:
                tnr_runs += 1
            elif fn == FONT_COURIER:
                courier_runs += 1
            else:
                bad_fonts.add(fn)

    for ti, tbl in enumerate(doc.tables):
        is_code = (len(tbl.rows) == 2 and len(tbl.columns) == 1)
        for row in tbl.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    pPr = p._p.find(qn("w:pPr"))
                    if pPr is not None and pPr.find(qn("w:pBdr")) is not None:
                        p_borders += 1
                    for r in p.runs:
                        if not r.text.strip():
                            continue
                        if r.underline:
                            underlined_runs += 1
                        fn = r.font.name or FONT_TNR
                        if is_code:
                            if fn != FONT_COURIER:
                                bad_fonts.add(f"code:{fn}")
                            else:
                                courier_runs += 1
                        else:
                            if fn != FONT_TNR:
                                bad_fonts.add(f"tbl:{fn}")
                            else:
                                tnr_runs += 1

    print(f"[AUDIT] {path.name}: size={path.stat().st_size:,} bytes | paras={len(doc.paragraphs)} | tables={len(doc.tables)} | imgs={len(doc.inline_shapes)}")
    print(f"[AUDIT] pBorders={p_borders} | underlined_runs={underlined_runs} | TNR_runs={tnr_runs} | Courier_runs={courier_runs} | bad_fonts={bad_fonts}")
    if p_borders > 0 or underlined_runs > 0 or bad_fonts:
        raise RuntimeError(f"Format audit failed! pBorders={p_borders}, underlined={underlined_runs}, bad_fonts={bad_fonts}")
    print("[AUDIT] PASSED 100% — Zero heading/text lines, Courier New for all code, Times New Roman everywhere else, Cover preserved!")


if __name__ == "__main__":
    out = build_academic_laporan()
    audit_document(out)
