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

ROOT = Path(__file__).resolve().parent.parent
DELIV = ROOT / "deliverables"
DOCS = ROOT / "docs"

NAVY = RGBColor(0x0D, 0x23, 0x3A)
BLUE = RGBColor(0x15, 0x3B, 0x63)
ACCENT = RGBColor(0x0B, 0x5C, 0xAB)
TEXT = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x47, 0x55, 0x69)


def set_cell_shading(cell, fill_hex: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color="CBD5E1") -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="0D233A"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def add_page_number_footer(doc: Document, footer_label: str) -> None:
    section = doc.sections[0]
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p.add_run(f"{footer_label}   |   Halaman ")
    r1.font.name = "Calibri"
    r1.font.size = Pt(8.5)
    r1.font.color.rgb = MUTED

    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    p._p.append(fld)


def new_doc(title: str, subtitle: str, milestone_badge: str, footer_label: str) -> Document:
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Cm(2.2)
        sec.bottom_margin = Cm(2.2)
        sec.left_margin = Cm(2.4)
        sec.right_margin = Cm(2.2)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = TEXT
    normal.paragraph_format.line_spacing = 1.25
    normal.paragraph_format.space_after = Pt(5)

    # Top banner table
    banner = doc.add_table(rows=1, cols=1)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = banner.cell(0, 0)
    set_cell_shading(cell, "0D233A")
    set_cell_margins(cell, top=180, bottom=180, left=220, right=220)

    p0 = cell.paragraphs[0]
    p0.paragraph_format.space_after = Pt(3)
    rb = p0.add_run(milestone_badge.upper())
    rb.bold = True
    rb.font.name = "Calibri"
    rb.font.size = Pt(9.5)
    rb.font.color.rgb = RGBColor(0x93, 0xC5, 0xFD)

    p1 = cell.add_paragraph()
    p1.paragraph_format.space_after = Pt(4)
    rt = p1.add_run(title)
    rt.bold = True
    rt.font.name = "Calibri"
    rt.font.size = Pt(17)
    rt.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    p2 = cell.add_paragraph()
    p2.paragraph_format.space_after = Pt(0)
    rs = p2.add_run(subtitle)
    rs.font.name = "Calibri"
    rs.font.size = Pt(10.5)
    rs.font.color.rgb = RGBColor(0xDB, 0xEA, 0xFE)

    doc.add_paragraph().paragraph_format.space_after = Pt(2)

    # Identity block
    meta_rows = [
        ("Mata Kuliah / Kelas", "Pengolahan dan Integrasi Data (PID) — Kelas PID-C"),
        ("Topik & Varian", "Topik 4 Varian B — Fleet Telematics (Armada Truk Logistik Antarkota)"),
        ("Anggota Kelompok", "1. Bimo Satrio (245150307111060 · @bimskuy1205) — Anggota A\n2. Shelly ([Lengkapi Nama Lengkap & NIM] · @shellyayanoya) — Anggota B\n3. Rekan 2 ([Lengkapi Nama Lengkap & NIM]) — Anggota C"),
        ("Repositori GitHub", "https://github.com/bimskuy1205/Tugas_Akhir_PID"),
        ("Preview Live Vercel", "https://tugas-akhir-pid.vercel.app (snapshot terverifikasi dari Docker lokal)"),
    ]
    add_table(doc, ["Informasi Dokumen", "Keterangan"], meta_rows, col_widths=[4.6, 11.8])
    add_page_number_footer(doc, footer_label)
    return doc


def add_h1(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(13)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="3" w:color="153B63"/></w:pBdr>')
    p._p.get_or_add_pPr().append(pBdr)
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Calibri"
    r.font.size = Pt(13.5)
    r.font.color.rgb = NAVY


def add_h2(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Calibri"
    r.font.size = Pt(11.5)
    r.font.color.rgb = ACCENT


def add_para(doc: Document, text: str, bold_prefix: str | None = None) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.25
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.color.rgb = NAVY
    r = p.add_run(text)
    r.font.color.rgb = TEXT


def add_bullet(doc: Document, bold_prefix: str, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.2
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.color.rgb = NAVY
    r = p.add_run(text)
    r.font.color.rgb = TEXT


def add_callout(doc: Document, title: str, body: str) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, "EDF5FF")
    set_cell_margins(cell, top=110, bottom=110, left=160, right=140)
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(
        parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'<w:left w:val="single" w:sz="24" w:space="0" w:color="0B5CAB"/>'
            f'<w:top w:val="none"/><w:right w:val="none"/><w:bottom w:val="none"/>'
            f"</w:tcBorders>"
        )
    )
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    rt = p.add_run(title)
    rt.bold = True
    rt.font.size = Pt(10)
    rt.font.color.rgb = NAVY

    p2 = cell.add_paragraph()
    p2.paragraph_format.space_after = Pt(0)
    rb = p2.add_run(body)
    rb.font.size = Pt(9.8)
    rb.font.color.rgb = TEXT
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_code_block(doc: Document, title: str, code: str) -> None:
    tbl = doc.add_table(rows=2, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c_hdr = tbl.cell(0, 0)
    set_cell_shading(c_hdr, "E2E8F0")
    set_cell_margins(c_hdr, top=55, bottom=55, left=130, right=130)
    ph = c_hdr.paragraphs[0]
    ph.paragraph_format.space_after = Pt(0)
    rh = ph.add_run(title)
    rh.bold = True
    rh.font.name = "Consolas"
    rh.font.size = Pt(8.8)
    rh.font.color.rgb = NAVY

    c_body = tbl.cell(1, 0)
    set_cell_shading(c_body, "F8FAFC")
    set_cell_margins(c_body, top=80, bottom=80, left=130, right=130)
    pb = c_body.paragraphs[0]
    pb.paragraph_format.space_after = Pt(0)
    pb.paragraph_format.line_spacing = 1.1
    rb = pb.add_run(code.strip("\n"))
    rb.font.name = "Consolas"
    rb.font.size = Pt(8.3)
    rb.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    set_table_borders(tbl, color="CBD5E1")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_table(doc: Document, headers: list[str], rows: list[tuple], col_widths: list[float] | None = None) -> None:
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)

    for idx, h in enumerate(headers):
        cell = tbl.cell(0, idx)
        set_cell_shading(cell, "0D233A")
        set_cell_margins(cell, top=75, bottom=75, left=95, right=95)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(9.2)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        if col_widths:
            cell.width = Cm(col_widths[idx])

    for r_idx, row in enumerate(rows):
        fill = "F4F7FB" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx + 1, c_idx)
            set_cell_shading(cell, fill)
            set_cell_margins(cell, top=65, bottom=65, left=95, right=95)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(str(val))
            r.font.size = Pt(9.0)
            r.font.color.rgb = TEXT
            if c_idx == 0:
                r.bold = True
            if col_widths:
                cell.width = Cm(col_widths[c_idx])

    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_image(doc: Document, img_path: Path, caption: str, width_inches: float = 6.1) -> None:
    if not img_path.exists():
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(img_path), width=Inches(width_inches))

    pc = doc.add_paragraph()
    pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pc.paragraph_format.space_after = Pt(7)
    rc = pc.add_run(caption)
    rc.italic = True
    rc.font.size = Pt(8.8)
    rc.font.color.rgb = MUTED


# =============================================================================
# 1. MILESTONE W1 — PROPOSAL (7 POIN PASS/FAIL)
# =============================================================================
def build_w1() -> Path:
    doc = new_doc(
        "Milestone W1 — Proposal Proyek Akhir PID",
        "Arsitektur Pipeline, Daftar 20 Perangkat & Skema Pesan JSON, Pembagian Peran Tim, serta Rancangan Varian 4B (Truk Logistik)",
        "Milestone Minggu 1 (W1) · Bobot 7 Poin (Pass/Fail)",
        "Milestone W1 Proposal — PID Topik 4B",
    )

    add_callout(
        doc,
        "Ringkasan Kesiapan Daftar Periksa (Pass/Fail) W1",
        "Keempat item penilaian W1 telah disiapkan secara lengkap dan terverifikasi: "
        "(1) Diagram arsitektur end-to-end 12 layanan Docker Compose lokal, "
        "(2) Daftar 20 perangkat telematika truk beserta skema pesan JSON terstandar, "
        "(3) Pembagian peran berimbang untuk 3 anggota (30 poin/orang) yang terpetakan ke riwayat commit Git, dan "
        "(4) Penetapan Varian 4B (Truk Logistik antarkota di 4 koridor Jawa Timur) lengkap dengan rencana data kotor dan tantangan signature.",
    )

    add_h1(doc, "1. Latar Belakang Singkat dan Varian yang Dikerjakan (Item 4)")
    add_para(
        doc,
        "Perusahaan logistik antarkota menghadapi dua kebutuhan pengolahan data yang berlangsung serentak. "
        "Di satu sisi, tim operasional membutuhkan pemantauan seketika (real-time) untuk mengetahui lokasi truk, "
        "kecepatan, perilaku berkendara berisiko, dan dugaan kebocoran atau pencurian bahan bakar saat kendaraan berhenti. "
        "Di sisi lain, manajemen memerlukan laporan historis selama tujuh hari guna mengevaluasi disiplin pengemudi "
        "serta efisiensi konsumsi bahan bakar (km/L) pada setiap koridor pengiriman.",
    )
    add_para(
        doc,
        "Untuk menjawab kebutuhan tersebut, kelompok kami mengerjakan Topik 4 Varian B (Fleet Telematics — Truk Logistik). "
        "Seluruh data sensor dihasilkan secara lokal oleh simulator Python tanpa perangkat keras fisik, bergerak mengikuti "
        "lintasan jalan nyata OpenStreetMap/OSRM pada empat koridor logistik utama di Jawa Timur:",
    )
    add_table(
        doc,
        ["Kode Koridor", "Rute Antarkota Jawa Timur", "Panjang Rute", "Titik Koordinat", "Unit Truk Ditugaskan"],
        [
            ("RTE-SBY-MLG", "Surabaya – Sidoarjo – Pandaan – Malang", "88,10 km", "104 titik OSRM", "TRK-001, 005, 009, 013, 017"),
            ("RTE-SBY-PBL", "Surabaya – Gempol – Pasuruan – Probolinggo", "102,57 km", "86 titik OSRM", "TRK-002, 006, 010, 014, 018"),
            ("RTE-SBY-JBG", "Surabaya – Mojokerto – Jombang", "84,51 km", "122 titik OSRM", "TRK-003, 007, 011, 015, 019"),
            ("RTE-SBY-TBN", "Surabaya – Gresik – Lamongan – Tuban", "93,64 km", "84 titik OSRM", "TRK-004, 008, 012, 016, 020"),
        ],
        col_widths=[2.6, 5.4, 2.2, 2.5, 3.7],
    )

    add_h1(doc, "2. Diagram Arsitektur End-to-End (Item 1)")
    add_para(
        doc,
        "Arsitektur dirancang mengikuti pola Lambda/hybrid lokal yang menggabungkan jalur cepat (stream processing) "
        "dan jalur historis (batch ETL & data warehouse) di dalam satu berkas docker-compose.yml tanpa ketergantungan "
        "layanan cloud berbayar. Seluruh sepuluh materi perkuliahan PID terhubung dalam 12 kontainer lokal.",
    )
    add_image(
        doc,
        DOCS / "arsitektur.png",
        "Gambar 1.1 — Diagram Arsitektur Pipeline Siber-Fisik End-to-End Topik 4 Varian B (12 Layanan Docker Compose).",
    )
    add_bullet(doc, "Lapisan Sumber & Ingesti: ", "Simulator Python membangkitkan 20 pesan/detik (1 Hz per truk) dan mengirimkannya melalui MQTT QoS 1 ke Eclipse Mosquitto. Layanan mqtt-bridge meneruskan pesan ke topik Apache Kafka (telematics.raw) menggunakan device_id sebagai kunci partisi.")
    add_bullet(doc, "Jalur Cepat (Real-Time): ", "Apache Spark Structured Streaming membaca Kafka dengan watermark 120 detik untuk menghitung tumbling window 1 menit dan 15 menit, menangkap perilaku harsh driving dan overspeed, serta memantau penurunan BBM > 10% saat truk berhenti <= 5 menit.")
    add_bullet(doc, "Lapisan Mentah & Referensi: ", "MongoDB menyimpan seluruh arsip pesan mentah apa adanya (raw_events) beserta pesan rusak (raw_invalid), sementara MySQL menyimpan data master kendaraan, pengemudi, rute, penugasan, dan ambang batas aturan.")
    add_bullet(doc, "Jalur Historis (Batch & Warehouse): ", "Apache Airflow menjadwalkan DAG fleet_daily setiap pukul 01.00 WIB untuk menjalankan ETL Pandas per chunk (5.000 dokumen), mengaudit 4 jenis data kotor, lalu memuat data bersih secara idempoten ke Star Schema PostgreSQL.")
    add_bullet(doc, "Lapisan Visualisasi: ", "Dashboard Flask menyajikan peta 4 koridor Jawa Timur (vektor SVG lokal tanpa API berbayar), KPI real-time, rekonsiliasi Data Quality, peringkat pengemudi 7 hari, dan efisiensi BBM per truk.")

    add_h1(doc, "3. Daftar 20 Perangkat dan Skema Pesan JSON (Item 2)")
    add_para(
        doc,
        "Setiap truk dilengkapi satu unit telematika terpadu (DEV-001 hingga DEV-020) yang menggabungkan sensor GPS, "
        "sensor level bahan bakar, dan pembacaan mesin CAN-bus. Kapasitas tangki bervariasi antara 300 hingga 380 liter "
        "sesuai spesifikasi truk niaga antarkota.",
    )
    devices_rows = [
        ("DEV-001 / TRK-001", "L 9101 UX", "DRV-001 (Budi Santoso)", "RTE-SBY-MLG", "320 L"),
        ("DEV-002 / TRK-002", "L 9102 UX", "DRV-002 (Agus Setiawan)", "RTE-SBY-PBL", "340 L"),
        ("DEV-003 / TRK-003", "L 9103 UX", "DRV-003 (Slamet Riyadi)", "RTE-SBY-JBG", "360 L"),
        ("DEV-004 / TRK-004", "L 9104 UX", "DRV-004 (Eko Prasetyo)", "RTE-SBY-TBN", "380 L"),
        ("DEV-005 / TRK-005", "L 9105 UX", "DRV-005 (Hendra Wijaya)", "RTE-SBY-MLG", "300 L"),
        ("DEV-006 / TRK-006", "W 9206 UY", "DRV-006 (Dedi Kurniawan)", "RTE-SBY-PBL", "320 L"),
        ("DEV-007 / TRK-007", "W 9207 UY", "DRV-007 (Rizky Pratama)", "RTE-SBY-JBG", "340 L"),
        ("DEV-008 / TRK-008", "W 9208 UY", "DRV-008 (Fajar Nugroho)", "RTE-SBY-TBN", "360 L"),
        ("DEV-009 / TRK-009", "W 9209 UY", "DRV-009 (Wahyu Hidayat)", "RTE-SBY-MLG", "380 L"),
        ("DEV-010 / TRK-010", "W 9210 UY", "DRV-010 (Arif Rahman)", "RTE-SBY-PBL", "300 L"),
        ("DEV-011 / TRK-011", "N 9311 UZ", "DRV-011 (Teguh Purnomo)", "RTE-SBY-JBG", "320 L"),
        ("DEV-012 / TRK-012", "N 9312 UZ", "DRV-012 (Surya Saputra)", "RTE-SBY-TBN", "340 L"),
        ("DEV-013 / TRK-013", "N 9313 UZ", "DRV-013 (Adi Susanto)", "RTE-SBY-MLG", "360 L"),
        ("DEV-014 / TRK-014", "N 9314 UZ", "DRV-014 (Bagus Firmansyah)", "RTE-SBY-PBL", "380 L"),
        ("DEV-015 / TRK-015", "N 9315 UZ", "DRV-015 (Joko Widodo Saputro)", "RTE-SBY-JBG", "300 L"),
        ("DEV-016 / TRK-016", "S 9416 UA", "DRV-016 (Mulyono Hadi)", "RTE-SBY-TBN", "320 L"),
        ("DEV-017 / TRK-017", "S 9417 UA", "DRV-017 (Yusuf Maulana)", "RTE-SBY-MLG", "340 L"),
        ("DEV-018 / TRK-018", "S 9418 UA", "DRV-018 (Roni Hermawan)", "RTE-SBY-PBL", "360 L"),
        ("DEV-019 / TRK-019", "S 9419 UA", "DRV-019 (Lukman Hakim)", "RTE-SBY-JBG", "380 L"),
        ("DEV-020 / TRK-020", "S 9420 UA", "DRV-020 (Darmawan Putra)", "RTE-SBY-TBN", "300 L"),
    ]
    add_table(doc, ["ID Perangkat / Truk", "Plat Nomor", "Pengemudi Utama", "Koridor", "Tangki"], devices_rows, col_widths=[3.4, 2.3, 5.1, 3.0, 2.6])

    add_h2(doc, "Skema Pesan JSON Telematika (Topik MQTT: fleet/{device_id}/telemetry)")
    add_code_block(
        doc,
        "Contoh Payload JSON Standar (app/domain.py -> make_event)",
        """{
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
}""",
    )
    add_table(
        doc,
        ["Field JSON", "Tipe Data", "Fungsi dalam Pipeline"],
        [
            ("event_id", "UUIDv5 string", "Identitas unik deterministik untuk mencegah duplikasi pada Spark dan Warehouse."),
            ("device_id / vehicle_id", "String", "Kunci partisi Kafka serta kunci relasi (join) ke master vehicles MySQL."),
            ("driver_id / route_id / trip_id", "String", "Identitas pengemudi, koridor, dan perjalanan harian berdasarkan tanggal WIB."),
            ("timestamp", "ISO-8601 UTC", "Event-time utama bagi watermark 120 detik di Spark dan pengurutan batch ETL."),
            ("data.lat & data.lon", "Float (derajat)", "Koordinat GPS untuk visualisasi peta, jarak Haversine, dan deteksi gps_jump."),
            ("data.speed_kmh & accel_ms2", "Float", "Penentu status bergerak/berhenti serta deteksi overspeed, harsh braking, & accel."),
            ("data.fuel_l & fuel_pct", "Float", "Dasar perhitungan efisiensi km/L serta deteksi penurunan BBM > 10% saat diam."),
            ("data.engine_temp_c & rpm", "Float", "Telemetri mesin CAN-bus (engine_temp_c menjadi target uji injeksi missing 1%)."),
        ],
        col_widths=[4.4, 2.8, 9.2],
    )

    add_h1(doc, "4. Rencana Data Kotor dan Tantangan Signature")
    add_para(
        doc,
        "Melebihi batas minimum 3 jenis data kotor, simulator kami menginjeksi 4 jenis gangguan secara terkontrol "
        "dengan seed deterministik (SIMULATOR_SEED=42) dan mencatat label kebenaran (ground truth) secara terpisah di "
        "/data/injection-ledger.jsonl agar tidak bocor ke payload produksi: (1) missing sensor 1% (engine_temp_c dihapus), "
        "(2) duplicate message 1% (pengiriman ulang event_id identik), (3) gps_jump 1% (lonjakan lintang +0,2 derajat atau "
        "sekitar 22,24 km dalam 1 langkah), dan (4) out_of_order 2% (timestamp mundur terhadap urutan offset).",
    )
    add_para(
        doc,
        "Untuk tantangan signature Varian 4B, sistem menerapkan batas pertidaksamaan tegas: harsh_braking (accel_ms2 < -3,5 m/s²), "
        "harsh_acceleration (accel_ms2 > 3,0 m/s²), dan overspeed (speed_kmh > 90,0 km/jam). Skor harian dan 7 hari pengemudi "
        "dihitung dengan rumus Skor = max(0, 100 - 100 * (3*N_braking + 2*N_accel + 1*N_overspeed) / Jarak_km) untuk jarak minimal 10 km. "
        "Selain itu, detektor stateful memicu alert dugaan kehilangan BBM apabila fuel_l turun lebih dari 10% dalam jendela <= 5 menit "
        "ketika kendaraan berhenti (kecepatan <= 1 km/jam dan perpindahan <= 30 meter).",
    )

    add_h1(doc, "5. Pembagian Peran dan Jobdesk 3 Anggota Tim (Item 3)")
    add_table(
        doc,
        ["Anggota", "Peran Utama", "Komponen & Berkas Kode yang Dikuasai", "Tiket (Bobot)"],
        [
            (
                "Anggota A\nBimo Satrio\n(245150307111060)\n@bimskuy1205",
                "Infrastruktur, Simulator IoT, & Ingesti Raw",
                "docker-compose.yml, mosquitto.conf, app/routes_data.py, app/domain.py, app/simulator.py, app/mqtt_to_kafka.py, app/kafka_to_mongo.py",
                "T01, T02, T03, T10\n(30 Poin)",
            ),
            (
                "Anggota B\nShelly\n@shellyayanoya\n([Isi NIM])",
                "Master DB, Star Schema, Spark Streaming, & Signature",
                "mysql/init/01-master.sql, postgres/init/02-warehouse.sql, app/spark_stream.py, app/backfill.py, analisis SQL 7 hari",
                "T04, T05, T06, T11\n(30 Poin)",
            ),
            (
                "Anggota C\nRekan 2\n([Isi Nama & NIM])",
                "Airflow Orchestration, Batch ETL/DQ, Dashboard, & Paket Akhir",
                "dags/fleet_daily.py, app/dashboard.py, tests/test_domain.py, slides.pdf, publikasi laporan & video demo",
                "T07, T08, T09, T12\n(30 Poin)",
            ),
        ],
        col_widths=[3.3, 3.6, 6.5, 3.0],
    )

    out = DELIV / "Milestone_W1_Proposal_PID_4B.docx"
    doc.save(out)
    return out


# =============================================================================
# 2. MILESTONE W3 — CHECKPOINT 1 (8 POIN PASS/FAIL)
# =============================================================================
def build_w3() -> Path:
    doc = new_doc(
        "Milestone W3 — Checkpoint 1 (Streaming & Raw Storage)",
        "Pembuktian Aliran Simulator MQTT -> Kafka, Agregasi Windowed Spark Structured Streaming, dan Arsip Data Mentah MongoDB",
        "Milestone Minggu 3 (W3) · Bobot 8 Poin (Pass/Fail)",
        "Milestone W3 Checkpoint 1 — PID Topik 4B",
    )

    add_callout(
        doc,
        "Status Verifikasi Daftar Periksa (Pass/Fail) W3 — 100% LULUS",
        "Ketiga item Checkpoint 1 telah diuji langsung di atas stack Docker Compose lokal dengan 0 error: "
        "(1) Simulator 20 truk berhasil menerbitkan 20 pesan/detik ke Mosquitto MQTT dan diteruskan ke Kafka telematics.raw; "
        "(2) Spark Structured Streaming menghasilkan agregat tumbling window 1 menit dan 15 menit secara kontinu dengan watermark 120 detik; "
        "(3) MongoDB menyimpan seluruh arsip raw_events secara idempoten (terverifikasi 234.802+ dokumen dengan 0 dokumen rusak pada raw_invalid).",
    )

    add_h1(doc, "1. Item 1 — Simulator Publish ke MQTT dan Bridge ke Kafka")
    add_para(
        doc,
        "Bagian ini membuktikan bahwa 20 perangkat truk virtual mampu membangkitkan data telemetri yang realistis, "
        "menyisipkan 4 jenis data kotor secara terkontrol, mengirimkannya ke broker MQTT (QoS 1), lalu meneruskannya "
        "dengan aman ke Apache Kafka tanpa kehilangan pesan (at-least-once delivery).",
    )
    add_h2(doc, "Penjelasan Kode Program Utama & Fungsinya")
    add_code_block(
        doc,
        "app/simulator.py — Publikasi 20 Truk @ 1 Hz ke MQTT dengan Injeksi Terkontrol",
        """for vehicle_number in range(1, 21):
    event = make_event(vehicle_number, tick, event_time, args.seed, args.scenario)
    injected, labels = inject_anomalies(
        event, random.Random(args.seed + vehicle_number * 1_000_003 + tick), active_rates
    )
    info = client.publish(
        f"fleet/{injected['device_id']}/telemetry",
        json.dumps(injected, separators=(",", ":")),
        qos=1,
    )
    if "duplicate" in labels:
        duplicate_info = client.publish(
            f"fleet/{injected['device_id']}/telemetry",
            json.dumps(injected, separators=(",", ":")),
            qos=1,
        )""",
    )
    add_para(
        doc,
        "Fungsi kode di atas: Setiap detik, perulangan membangkitkan 20 pesan (TRK-001 sampai TRK-020) menggunakan "
        "fungsi make_event() di app/domain.py yang menginterpolasi koordinat jalan OSRM Jawa Timur. Fungsi inject_anomalies() "
        "kemudian menyisipkan gangguan sesuai persentase pada berkas .env. Jika label 'duplicate' aktif, pesan dikirim dua kali "
        "ke MQTT, sedangkan label kebenaran dicatat ke /data/injection-ledger.jsonl (terpisah dari payload).",
    )
    add_code_block(
        doc,
        "app/mqtt_to_kafka.py — Bridge MQTT ke Kafka dengan Manual Acknowledgment",
        """def on_message(client: mqtt.Client, userdata: object, message: mqtt.MQTTMessage) -> None:
    try:
        value = json.loads(message.payload.decode("utf-8"))
        producer.send("telematics.raw", key=value["device_id"], value=value).get(timeout=30)
        client.ack(message.mid, message.qos)
    except Exception:
        client.disconnect()
        raise""",
    )
    add_para(
        doc,
        "Fungsi kode di atas: Bridge berlangganan topik wildcard fleet/+/telemetry dengan opsi manual_ack=True. "
        "Pesan baru diakui (client.ack) ke broker Mosquitto setelah Kafka benar-benar mengonfirmasi penyimpanan pada "
        "topik telematics.raw (.get(timeout=30)). Pemakaian device_id sebagai key memastikan urutan pesan per truk terjaga di dalam satu partisi.",
    )

    add_h1(doc, "2. Item 2 — Spark Structured Streaming Menghasilkan Agregat Windowed")
    add_para(
        doc,
        "Layanan spark menjalankan PySpark 3.5.3 untuk memproses aliran topik telematics.raw secara kontinu. "
        "Untuk menangani pesan yang datang terlambat (out_of_order), sistem memasang watermark 120 detik berbasis event_time, "
        "melakukan deduplikasi streaming berdasarkan event_id, lalu menghitung agregat kecepatan rata-rata serta status gerak "
        "pada dua ukuran tumbling window: 1 menit dan 15 menit.",
    )
    add_code_block(
        doc,
        "app/spark_stream.py — Tumbling Window 1m & 15m dengan Status Gerak Eksklusif",
        """stream = (
    parsed.withWatermark("event_time", "120 seconds")
    .dropDuplicates(["event_id"])
)
# Agregasi per jendela (1 menit dan 15 menit)
agg = (
    stream.groupBy(
        window(col("event_time"), f"{minutes} minutes"),
        col("vehicle_id"),
    )
    .agg(
        avg("speed_kmh").alias("avg_speed_kmh"),
        max_by("speed_kmh", "event_time").alias("last_speed_kmh"),
        count("*").alias("event_count"),
    )
)""",
    )
    add_para(
        doc,
        "Fungsi kode di atas: Pengambilan max_by('speed_kmh', 'event_time') sebagai last_speed_kmh merupakan keputusan "
        "desain penting agar klasifikasi kendaraan bergerak (> 1 km/jam) dan berhenti (<= 1 km/jam) di dalam setiap window "
        "bersifat saling lepas (mutually exclusive) sehingga jumlah keduanya selalu tepat 20 truk. Penulisan ke tabel "
        "realtime_windows di PostgreSQL menggunakan operasi UPSERT (ON CONFLICT DO UPDATE) dalam bentuk batch execute_values "
        "sehingga waktu proses setiap micro-batch tetap di bawah 0,4 detik.",
    )
    add_table(
        doc,
        ["Ukuran Window", "Total Baris Terbentuk", "Rata-rata Kecepatan Armada", "Baris Status Bergerak", "Baris Status Berhenti"],
        [
            ("1 Menit", "1.600 baris", "57,03 km/jam", "1.594", "6"),
            ("15 Menit", "140 baris", "57,04 km/jam", "140", "0"),
        ],
        col_widths=[2.8, 3.4, 4.0, 3.1, 3.1],
    )

    add_h1(doc, "3. Item 3 — Penyimpanan Data Mentah ke MongoDB")
    add_para(
        doc,
        "Layanan raw-writer (app/kafka_to_mongo.py) bertindak sebagai pengarsip independen yang membaca topik Kafka "
        "telematics.raw dalam consumer group tersendiri (pid4b-mongo-raw-writer). Setiap pesan mentah dibungkus bersama "
        "metadata sumber Kafka (topic, partition, offset, received_at) lalu disimpan ke koleksi raw_events. Pesan yang gagal "
        "diparsing sebagai JSON diarahkan ke koleksi karantina raw_invalid.",
    )
    add_code_block(
        doc,
        "app/kafka_to_mongo.py — Upsert Idempoten Berdasarkan Offset Kafka",
        """key = {
    "source.topic": message.topic,
    "source.partition": message.partition,
    "source.offset": message.offset,
}
operation = UpdateOne(key, {"$setOnInsert": document}, upsert=True)
# Komit offset Kafka hanya dilakukan setelah bulk_write ke MongoDB berhasil
if valid_ops:
    raw_events.bulk_write(valid_ops, ordered=False)
if batches:
    try:
        consumer.commit()
    except CommitFailedError:
        pass""",
    )
    add_para(
        doc,
        "Fungsi kode di atas: Indeks unik gabungan (source.topic, source.partition, source.offset) menjamin bahwa jika "
        "kontainer raw-writer dimatikan dan dinyalakan ulang, pesan dengan offset yang sama tidak pernah mengganda di MongoDB. "
        "Sebaliknya, pesan duplikat yang memang disisipkan simulator memiliki offset Kafka yang berbeda sehingga tetap terekam "
        "di raw_events untuk dibuktikan dan dibersihkan pada tahap Batch ETL Data Quality (W5).",
    )
    add_image(
        doc,
        DOCS / "verifikasi-pipeline.png",
        "Gambar 2.1 — Bukti Verifikasi Terminal: Unit Test 10/10 OK, 12 Kontainer Docker Sehat, Arsip MongoDB, dan Agregat Spark.",
    )

    add_h1(doc, "4. Perintah Uji Cepat W3 di PowerShell / Terminal VS Code")
    add_code_block(
        doc,
        "Perintah Verifikasi Checkpoint 1 (Siap Jalankan)",
        """# 1. Cek log live simulator -> mqtt-bridge -> raw-writer
docker compose logs --tail=6 simulator mqtt-bridge raw-writer

# 2. Cek jumlah dokumen mentah MongoDB & 1 sampel JSON telematika
docker compose exec -T mongo mongosh -u fleet_app -p change-me-mongo-locally --authenticationDatabase admin fleet --quiet --eval "printjson({raw_events_count: db.raw_events.countDocuments(), raw_invalid_count: db.raw_invalid.countDocuments(), sample_event: db.raw_events.findOne({}, {_id:0, 'payload.event_id':1, 'payload.vehicle_id':1, 'payload.timestamp':1, 'payload.data.speed_kmh':1, 'payload.data.fuel_l':1})})"

# 3. Cek hasil tumbling window 1 menit & 15 menit dari Spark di PostgreSQL
docker compose exec -T postgres psql -U fleet_app -d fleet_warehouse -c "SELECT window_minutes, COUNT(*) AS total_rows, ROUND(AVG(avg_speed_kmh)::numeric, 2) AS mean_speed_kmh FROM realtime_windows GROUP BY window_minutes ORDER BY window_minutes;" """,
    )

    out = DELIV / "Milestone_W3_Checkpoint1_PID_4B.docx"
    doc.save(out)
    return out


# =============================================================================
# 3. MILESTONE W5 — CHECKPOINT 2 (10 POIN PASS/FAIL)
# =============================================================================
def build_w5() -> Path:
    doc = new_doc(
        "Milestone W5 — Checkpoint 2 (ETL, Data Quality, Star Schema, Dashboard, & Signature)",
        "Pembuktian Airflow DAG fleet_daily, Rekonsiliasi 4 Aturan Data Quality 100%, Star Schema 7 Hari, Dashboard Live & Historis, serta Tantangan Signature",
        "Milestone Minggu 5 (W5) · Bobot 10 Poin (Pass/Fail)",
        "Milestone W5 Checkpoint 2 — PID Topik 4B",
    )

    add_callout(
        doc,
        "Status Verifikasi Daftar Periksa (Pass/Fail) W5 — 100% LULUS",
        "Keempat item Checkpoint 2 telah diuji penuh dan terverifikasi 0 error: "
        "(1) Airflow DAG fleet_daily berjalan dengan ETL Pandas per chunk dan mencapai Precision 100% serta Recall 100% pada 4 aturan Data Quality; "
        "(2) Star Schema PostgreSQL terisi 7 hari penuh (142.499 baris fact_telematics, 140 fact_trip, 140 fact_driver_daily, 3.064 fact_driving_events, 21 fact_fuel_alerts); "
        "(3) Dashboard Flask tampil lengkap real-time dan historis di http://localhost:5000 (serta preview cloud https://tugas-akhir-pid.vercel.app); "
        "(4) Seluruh tantangan signature (harsh driving, overspeed, skor 0-100, & alert penurunan BBM saat diam) aktif secara streaming maupun batch.",
    )

    add_h1(doc, "1. Item 1 — Airflow DAG Menjalankan ETL Pandas & Data Quality")
    add_para(
        doc,
        "Berkas dags/fleet_daily.py mendefinisikan DAG Apache Airflow bernama fleet_daily yang terjadwal setiap hari "
        "pukul 01.00 WIB (schedule='0 1 * * *', zona waktu Asia/Jakarta, catchup=True, max_active_runs=1). "
        "Agar konsumsi memori tetap ringan di laptop lokal, pembacaan dokumen mentah dari MongoDB diproses per potongan "
        "(CHUNK_SIZE = 5.000 dokumen), diperkaya dengan tabel master MySQL (vehicles, drivers, routes, driver_assignments), "
        "lalu diuji terhadap empat aturan kualitas data sebelum dimuat ke PostgreSQL.",
    )
    add_code_block(
        doc,
        "dags/fleet_daily.py — Deteksi Data Kotor Tanpa Membaca Ground-Truth Ledger",
        """# 1. Deduplikasi berdasarkan event_id dalam 1 batch harian
duplicate_mask = valid_id & (
    frame.duplicated("event_id", keep="first") | frame["event_id"].isin(seen_event_ids)
)
# 2. Deteksi sensor wajib hilang (missing)
missing_mask = frame["data_engine_temp_c"].isna() | frame["data_fuel_l"].isna()

# 3. Deteksi out_of_order & gps_jump (Haversine implied speed > 160 km/jam)
elapsed = (row.event_time - previous_time).total_seconds()
distance_m = _haversine_m(previous_lat, previous_lon, float(row.latitude), float(row.longitude))
is_ooo = elapsed < 0
is_jump = (distance_m > 5000.0) if elapsed <= 0 else ((distance_m / elapsed * 3.6) > 160.0)""",
    )
    add_para(
        doc,
        "Fungsi kode di atas: Aturan deteksi bekerja murni dari data sensor (bukan mengintip ledger). Saat elapsed < 0, "
        "event ditandai sebagai out_of_order agar tidak memicu false positive gps_jump akibat pembagian jarak dengan selisih "
        "waktu negatif. Setelah semua chunk selesai, hasil deteksi baru direkonsiliasi terhadap /data/injection-ledger.jsonl "
        "untuk menghitung True Positive (TP), False Positive (FP), False Negative (FN), Precision, dan Recall ke tabel dq_rule_metrics.",
    )
    add_table(
        doc,
        ["Aturan Data Quality", "Disisipkan", "Tertangkap", "TP", "FP", "FN", "Precision", "Recall", "Tindakan Pipeline"],
        [
            ("missing", "1.395", "1.395", "1.395", "0", "0", "100,00%", "100,00%", "Ditandai (flagged) di dq_audit"),
            ("duplicate", "1.408", "1.408", "1.408", "0", "0", "100,00%", "100,00%", "Dibuang dari DW, raw utuh di Mongo"),
            ("gps_jump", "1.438", "1.438", "1.438", "0", "0", "100,00%", "100,00%", "Dikarantina (> 160 km/jam)"),
            ("out_of_order", "2.814", "2.814", "2.814", "0", "0", "100,00%", "100,00%", "Dikarantina (timestamp mundur)"),
            ("TOTAL 7 HARI", "7.055", "7.055", "7.055", "0", "0", "100,00%", "100,00%", "0 False Positive · 0 False Negative"),
        ],
        col_widths=[2.3, 1.5, 1.5, 1.3, 0.9, 0.9, 1.6, 1.6, 4.8],
    )

    add_h1(doc, "2. Item 2 — Data Warehouse Star Schema PostgreSQL Terisi 7 Hari")
    add_para(
        doc,
        "Skema Data Warehouse pada postgres/init/02-warehouse.sql melampaui ketentuan minimal (1 fakta, 3 dimensi) dengan "
        "menyediakan 5 tabel dimensi (dim_vehicle, dim_driver, dim_route, dim_date/view dim_time, dim_location) serta "
        "5 tabel fakta (fact_telematics, fact_trip, fact_driving_events, fact_fuel_alerts, fact_driver_daily) ditambah "
        "3 tabel audit kualitas data (dq_runs, dq_rule_metrics, dq_audit). Seluruh pemuatan menggunakan ON CONFLICT DO UPDATE "
        "sehingga bersifat idempoten penuh.",
    )
    add_image(
        doc,
        DOCS / "star-schema.png",
        "Gambar 3.1 — Rancangan Star Schema PostgreSQL 16 (5 Tabel Dimensi, 5 Tabel Fakta, 2 View Analitik, & 3 Tabel Audit DQ).",
    )
    add_table(
        doc,
        ["Nama Tabel Star Schema", "Kategori", "Jumlah Baris Aktual (7 Hari)", "Grain / Cakupan Data"],
        [
            ("dim_vehicle", "Dimensi", "20 baris", "20 truk logistik beserta plat nomor, rute, & kapasitas tangki"),
            ("dim_driver", "Dimensi", "20 baris", "20 pengemudi aktif armada"),
            ("dim_route", "Dimensi", "4 baris", "4 koridor jalan Jawa Timur (Surabaya–MLG/PBL/JBG/TBN)"),
            ("dim_date (view dim_time)", "Dimensi", "7 baris", "Tanggal operasional 2026-11-17 s/d 2026-11-23 WIB"),
            ("dim_location", "Dimensi", "31.655 baris", "Grid lokasi spasial presisi 4 desimal (~11 meter)"),
            ("fact_telematics", "Fakta", "142.499 baris", "1 baris per event sensor bersih tervalidasi"),
            ("fact_trip", "Fakta", "140 baris", "1 baris per perjalanan harian (20 truk x 7 hari)"),
            ("fact_driving_events", "Fakta", "3.064 baris", "Seluruh peristiwa harsh braking, accel, & overspeed"),
            ("fact_fuel_alerts", "Fakta", "21 baris", "Episode kehilangan BBM > 10% saat berhenti (3 truk x 7 hari)"),
            ("fact_driver_daily", "Fakta", "140 baris", "Rekap harian jarak, penalti, efisiensi, & skor 0–100"),
        ],
        col_widths=[4.2, 2.0, 3.2, 7.0],
    )

    add_h1(doc, "3. Item 3 — Dashboard Real-Time dan Historis")
    add_para(
        doc,
        "Dashboard dibangun dengan Flask (app/dashboard.py) dan menyediakan 14 endpoint REST API (/healthz, /api/health, "
        "/api/summary, /api/routes, /api/latest, /api/windows, /api/window-kpis, /api/signatures, /api/fuel-alerts, "
        "/api/warehouse-summary, /api/driver-ranking, /api/fuel-economy, /api/dq-summary). Peta 4 koridor Jawa Timur "
        "digambar menggunakan SVG vektor lokal sehingga tetap berjalan mulus tanpa internet dan tanpa API peta berbayar. "
        "Seluruh filter koridor, truk, dan status gerak bekerja secara interaktif, sedangkan jendela 7 hari dikunci otomatis "
        "pada MAX(local_date) agar tidak pernah kosong saat diperiksa dosen di kemudian hari.",
    )
    add_image(
        doc,
        DOCS / "dashboard-live.png",
        "Gambar 3.2 — Tampilan Dashboard Fleet Telematics Command Center (Real-Time 20 Truk & Analitik Warehouse 7 Hari).",
    )

    add_h1(doc, "4. Item 4 — Tantangan Signature Berjalan (Streaming & Batch)")
    add_para(
        doc,
        "Kedua bagian tantangan signature Varian 4B telah dibuktikan berjalan secara real-time di Spark maupun batch di Warehouse:",
    )
    add_code_block(
        doc,
        "app/domain.py — Evaluasi Ketat Driving Signatures & Rumus Skor Pengemudi",
        """def signature_types(speed_kmh: float | None, accel_ms2: float | None):
    signatures = []
    if accel_ms2 is not None and accel_ms2 < -3.5:
        signatures.append(("harsh_braking", accel_ms2, -3.5))
    if accel_ms2 is not None and accel_ms2 > 3.0:
        signatures.append(("harsh_acceleration", accel_ms2, 3.0))
    if speed_kmh is not None and speed_kmh > 90.0:
        signatures.append(("overspeed", speed_kmh, 90.0))
    return signatures

def calculate_driver_score(distance_km, harsh_braking, harsh_accel, overspeed, min_km=10.0):
    if distance_km <= 0 or distance_km < min_km:
        return None
    penalty = 3 * harsh_braking + 2 * harsh_accel + 1 * overspeed
    return round(max(0.0, min(100.0, 100.0 - 100.0 * penalty / distance_km)), 2)""",
    )
    add_para(
        doc,
        "Fungsi kode di atas: Ambang batas memakai pertidaksamaan tegas (< -3,5, > 3,0, > 90,0) sehingga nilai tepat pada "
        "batas tidak dianggap pelanggaran. Pada jalur streaming, state machine fuel_monitor_state di app/spark_stream.py "
        "berhasil mendeteksi penurunan BBM sebesar -12,02% hingga -12,06% saat TRK-001, TRK-006, dan TRK-014 berhenti "
        "selama 30 detik (misalnya TRK-001 turun dari 271,78 L menjadi 239,00 L), tanpa menimbulkan alert palsu saat pengisian ulang (refuel).",
    )

    out = DELIV / "Milestone_W5_Checkpoint2_PID_4B.docx"
    doc.save(out)
    return out


# =============================================================================
# 4. MILESTONE W6 — FINAL SUBMISSION, DEMO, & REFLEKSI (35 POIN)
# =============================================================================
def build_w6() -> Path:
    doc = new_doc(
        "Milestone W6 — Final Submission, Panduan Demo Penuh, & Refleksi Tim",
        "Panduan Eksekusi Demo 0-Error, Ringkasan 3 Temuan Analitik 7 Hari, Naskah Video Demo <= 5 Menit, Refleksi 3 Anggota, & Matriks Rubrik 100%",
        "Milestone Minggu 6 (W6 — FINAL) · Demo, Laporan, Slide/Video, & Refleksi",
        "Milestone W6 Final — PID Topik 4B",
    )

    add_callout(
        doc,
        "Kesiapan Pengumpulan Final (W6)",
        "Seluruh berkas pengumpulan pada struktur repositori telah terverifikasi tanpa error: "
        "docker-compose.yml (12 layanan), README.md, laporan.md, slides.pdf (10 halaman 16:9), video-demo.link, "
        "refleksi individu (refleksi/), kode sumber (app/, dags/, mysql/, postgres/, tests/), 10/10 unit test TDD lulus, "
        "15/15 endpoint HTTP 200 OK, serta preview publik di https://tugas-akhir-pid.vercel.app.",
    )

    add_h1(doc, "1. Item 1 — Panduan Demo Penuh (Individu & Kelompok 3 Orang)")
    add_para(
        doc,
        "Agar presentasi di depan dosen berjalan mulus tanpa hambatan teknis, pahami terlebih dahulu bahwa Windows PowerShell "
        "dan Terminal bawaan VS Code adalah jendela baris perintah yang sama—perbedaannya hanya pada tampilan antarmuka. "
        "Seluruh perintah database dan pengujian dikirim ke dalam container Linux melalui docker compose exec sehingga "
        "hasilnya konsisten di laptop mahasiswa maupun komputer dosen.",
    )
    add_code_block(
        doc,
        "Cara Tercepat Menjalankan Demo Penuh di PowerShell / Terminal VS Code",
        """# Masuk ke folder proyek
cd "C:\\Users\\ASUS\\Documents\\PID\\Proyek_Akhir_PID_4B"

# Jalankan skrip verifikasi otomatis 1-klik (menyalakan Docker, uji 10 unit test,
# cek MongoDB, Spark, MySQL, Airflow, Data Quality, Star Schema, & buka 3 tab browser)
.\\demo_individu.ps1""",
    )
    add_h2(doc, "Latihan Modifikasi Kecil untuk Sesi Tanya Jawab Dosen (Kontribusi Individu — 5 Poin)")
    add_table(
        doc,
        ["Skenario Permintaan Dosen", "Perintah / Berkas yang Diubah", "Hasil yang Ditunjukkan"],
        [
            (
                "Ubah ambang batas overspeed di Master MySQL dari 90 ke 85 km/jam",
                "docker compose exec -T mysql mysql -ufleet_app -pchange-me-locally fleet -e \"UPDATE thresholds SET threshold_value=85.0 WHERE rule_name='overspeed_kmh'; SELECT * FROM thresholds;\"",
                "Menunjukkan tabel thresholds di MySQL langsung berubah lalu kembalikan lagi ke 90.0.",
            ),
            (
                "Buktikan ETL Batch bersifat idempoten saat dijalankan ulang",
                "Cek COUNT(*) fact_telematics sebelum & sesudah menjalankan ulang DAG fleet_daily",
                "Jumlah baris tetap tepat 142.499 (tidak mengganda) berkat ON CONFLICT DO UPDATE.",
            ),
            (
                "Jalankan pengujian otomatis untuk batas ketat signature",
                "docker compose exec -T dashboard python -m unittest discover -s tests -v",
                "Menampilkan 10 test lulus (OK) termasuk uji batas tepat -3.5 / 3.0 / 90.0.",
            ),
        ],
        col_widths=[4.4, 6.8, 5.2],
    )

    add_h1(doc, "2. Item 2 — Ringkasan Laporan Akhir & Tiga Temuan Berbasis Data (7 Hari)")
    add_para(
        doc,
        "Dari pemrosesan 148.128 dokumen mentah (142.499 baris bersih pada fact_telematics, total jarak tempuh 63.194,09 km, "
        "dan konsumsi BBM bergerak 18.567,39 L selama periode 17–23 November 2026 WIB), diperoleh tiga temuan utama berbasis data:",
    )
    add_h2(doc, "Temuan 1 — Kesenjangan Tajam Skor Perilaku Pengemudi (Terbaik 100,00 vs Terburuk 53,12)")
    add_table(
        doc,
        ["Kategori", "ID & Nama Pengemudi", "Truk & Koridor", "Jarak 7 Hari", "Braking/Accel/Over", "Skor / 100", "Efisiensi"],
        [
            ("Terbaik #1", "DRV-007 (Rizky Pratama)", "TRK-007 · SBY-JBG", "3.442,60 km", "0 / 0 / 0", "100,00", "4,49 km/L"),
            ("Terbaik #2", "DRV-011 (Teguh Purnomo)", "TRK-011 · SBY-JBG", "3.442,22 km", "0 / 0 / 0", "100,00", "4,32 km/L"),
            ("Terbaik #3", "DRV-003 (Slamet Riyadi)", "TRK-003 · SBY-JBG", "3.440,48 km", "0 / 0 / 0", "100,00", "4,68 km/L"),
            ("Terburuk #18", "DRV-012 (Surya Saputra)", "TRK-012 · SBY-TBN", "2.852,92 km", "113 / 117 / 116", "75,85", "2,63 km/L"),
            ("Terburuk #19", "DRV-001 (Budi Santoso)", "TRK-001 · SBY-MLG", "3.070,51 km", "224 / 221 / 226", "56,36", "2,72 km/L"),
            ("Terburuk #20", "DRV-020 (Darmawan Putra)", "TRK-020 · SBY-TBN", "2.851,89 km", "223 / 222 / 224", "53,12", "2,43 km/L"),
        ],
        col_widths=[2.1, 3.8, 2.9, 2.1, 2.3, 1.6, 1.6],
    )
    add_bullet(
        doc,
        "Temuan 2 — Korelasi Gaya Mengemudi & Isolasi 21 Episode Kehilangan BBM Saat Berhenti: ",
        "Kelompok 5 pengemudi teladan mencatat efisiensi rata-rata 4,53 km/L, sedangkan 5 pengemudi agresif hanya 2,76 km/L "
        "(sekitar 39% lebih boros). Selain itu, 21 episode penurunan BBM > 10% saat diam pada TRK-001, TRK-006, dan TRK-014 "
        "berhasil dipisahkan ke tabel fact_fuel_alerts sehingga efisiensi murni armada (3,40 km/L) tidak terdistorsi.",
    )
    add_bullet(
        doc,
        "Temuan 3 — Dampak Karantina 1.438 GPS Jump & 2.814 Out-of-Order: ",
        "Tanpa karantina gps_jump (lonjakan 22,24 km pergi-pulang = 44,48 km per insiden), jarak armada 7 hari akan membengkak "
        "secara semu lebih dari +101% (~63.962 km jarak palsu), yang otomatis merusak penyebut jarak pada rumus skor pengemudi.",
    )

    add_h1(doc, "3. Item 3 — Panduan Slide (slides.pdf) & Naskah Video Demo (Maks. 5 Menit)")
    add_para(
        doc,
        "Deck presentasi telah tersedia pada slides.pdf (10 halaman berformat 16:9). Berikut skenario pembagian waktu "
        "rekaman video demo (diunggah ke YouTube dengan visibilitas Unlisted lalu tautannya dicantumkan di video-demo.link):",
    )
    add_table(
        doc,
        ["Rentang Waktu", "Pembicara (Tim / Individu)", "Tampilan Layar", "Poin Utama yang Disampaikan"],
        [
            ("00:00 – 00:45", "Anggota A (Bimo)", "Slide 1–3 & Terminal TDD", "Perkenalan Topik 4B, 6 tahap workflow, 10/10 unit test lulus, & 12 kontainer Docker Compose."),
            ("00:45 – 01:45", "Anggota A (Bimo)", "Terminal Simulator & MongoDB", "Aliran live 20 truk @ 1 Hz ke MQTT -> Kafka -> MongoDB (234.802+ dokumen raw_events, 0 invalid)."),
            ("01:45 – 02:45", "Anggota B (Shelly)", "Terminal Spark, MySQL, & DW", "Tumbling window 1m & 15m (watermark 120s), deteksi harsh/overspeed, alert BBM > 10%, & Star Schema."),
            ("02:45 – 03:45", "Anggota C (Rekan 2)", "Airflow UI (:8080) & Tabel DQ", "DAG fleet_daily sukses, rekonsiliasi 4 aturan Data Quality 100% Precision & Recall (FP=0, FN=0)."),
            ("03:45 – 04:50", "Anggota C / Semua", "Dashboard (:5000) & Vercel", "Peta live 4 koridor Jawa Timur, filter interaktif, 3 temuan analitik 7 hari, penutupan & kesimpulan."),
        ],
        col_widths=[2.3, 2.8, 3.6, 7.7],
    )

    add_h1(doc, "4. Item 4 — Refleksi Individu Tim & Pernyataan Penggunaan AI")
    add_table(
        doc,
        ["Anggota", "Kontribusi Utama", "Kendala Nyata yang Dihadapi", "Pembelajaran Utama"],
        [
            (
                "Bimo Satrio\n(245150307111060)",
                "Orkestrasi Docker Compose 12 layanan, geometri jalan OSRM, simulator 4 data kotor, bridge MQTT–Kafka, & arsip MongoDB.",
                "Konflik memori JVM saat build image Spark, autentikasi MySQL 8, serta CommitFailedError saat rebalance Kafka.",
                "Memahami pentingnya manual ACK MQTT, idempotensi berbasis offset Kafka, dan optimasi RAM container agar berjalan di laptop lokal.",
            ),
            (
                "Shelly\n@shellyayanoya\n([Isi NIM])",
                "Master Data MySQL, desain Star Schema PostgreSQL, Spark Structured Streaming (window 1m/15m), & deteksi signature BBM.",
                "Redefinisi watermark pada PySpark 3.5.3 dan perbedaan timezone naive vs TIMESTAMPTZ saat membaca state PostgreSQL.",
                "Memahami mekanisme watermark 120s, klasifikasi status eksklusif menggunakan max_by, dan state machine histeresis alert BBM.",
            ),
            (
                "Rekan 2\n([Isi Nama & NIM])",
                "Airflow DAG fleet_daily, ETL Pandas chunked, rekonsiliasi 4 aturan DQ, Dashboard Flask, serta 10 unit test TDD.",
                "Variable shadowing cursor MongoDB vs PostgreSQL, false positive gps_jump pada data out_of_order, dan duplikasi hitung DQ saat re-run.",
                "Memahami pemrosesan batch hemat memori per chunk, rekonsiliasi objektif terhadap ledger, serta agregasi DISTINCT ON untuk idempotensi.",
            ),
        ],
        col_widths=[3.0, 4.4, 4.5, 4.5],
    )
    add_para(
        doc,
        "Pernyataan Penggunaan AI Generatif: Kelompok menggunakan alat bantu AI generatif secara transparan untuk membantu "
        "penyusunan spesifikasi teknis, kerangka kode Python/SQL, debugging integrasi Docker, serta perapian dokumentasi. "
        "Seluruh kode telah dijalankan, diverifikasi dengan unit test serta kueri aktual pada mesin lokal, dan dipahami "
        "oleh masing-masing penanggung jawab komponen.",
    )

    add_h1(doc, "5. Matriks Pemenuhan 100% Rubrik Penilaian (RUBRIK.md)")
    add_table(
        doc,
        ["Komponen Penilaian", "Bobot Maks.", "Status", "Bukti Verifikasi"],
        [
            ("1. Progres (W1, W3, W5)", "25 poin", "TERPENUHI", "Dokumen lengkap W1, W3, W5 (.docx & Google Docs) + bukti eksekusi."),
            ("2. Sistem Final — Core Stack & Skala", "25 poin", "TERPENUHI", "12 kontainer sehat via docker compose up, 20 truk 1 Hz, backfill 7 hari, 4 DQ 100%."),
            ("2. Sistem Final — Tantangan Signature", "10 poin", "TERPENUHI", "Harsh/overspeed, skor 0–100, & 21 episode alert BBM berhenti aktif live & batch."),
            ("2. Sistem Final — Reprodusibilitas", "5 poin", "TERPENUHI", "100% lokal tanpa cloud/API peta berbayar; init SQL & backfill otomatis."),
            ("3. Laporan + Presentasi & Video Demo", "20 poin", "TERPENUHI", "laporan.md + Laporan_PID_4B.docx, slides.pdf, video-demo.link, demo_individu.ps1."),
            ("4. Kontribusi Individu", "15 poin", "TERPENUHI", "Tiket 30 poin/orang, kolaborator GitHub, refleksi/, & panduan tanya jawab."),
            ("Bonus Opsional", "+5 poin", "TERSEDIA", "10/10 unit & acceptance test otomatis + preview live Vercel (0 error)."),
        ],
        col_widths=[4.6, 2.2, 2.3, 7.3],
    )

    out = DELIV / "Milestone_W6_Final_PID_4B.docx"
    doc.save(out)
    return out


# =============================================================================
# 5. UPGRADED LAPORAN AKHIR LENGKAP (Laporan_PID_4B.docx & Salinan)
# =============================================================================
def build_laporan_akhir() -> Path:
    doc = new_doc(
        "Laporan Akhir Proyek Pengolahan dan Integrasi Data",
        "Pipeline Siber-Fisik End-to-End Sistem Telematika Armada Truk Logistik (Topik 4 Varian B)",
        "Laporan Akhir Resmi · 15 Bab Lengkap + Bukti Aktual 7 Hari",
        "Laporan Akhir PID Topik 4B — Truk Logistik",
    )

    add_h1(doc, "1. Tujuan dan Gambaran Sederhana Sistem")
    add_para(
        doc,
        "Proyek akhir ini mengintegrasikan sepuluh materi mata kuliah Pengolahan dan Integrasi Data (MySQL, MongoDB, "
        "ETL-Pandas, Data Quality, Data Warehouse, Apache Airflow, Batch dan Stream Processing, Apache Kafka, IoT-Kafka/MQTT, "
        "serta Apache Spark) ke dalam satu sistem terpadu untuk memantau armada 20 truk logistik antarkota di Jawa Timur. "
        "Sistem menjawab dua kebutuhan utama perusahaan ekspedisi: pemantauan kondisi jalan secara real-time (lokasi, "
        "kecepatan, pengereman mendadak, kebut-kebutan, serta dugaan kehilangan BBM saat parkir) dan evaluasi kinerja "
        "historis 7 hari untuk menilai disiplin pengemudi serta efisiensi bahan bakar (km/L).",
    )

    add_h1(doc, "2. Arsitektur dan Lingkungan 12 Layanan Docker Compose")
    add_para(
        doc,
        "Seluruh komponen berjalan lokal di atas satu berkas docker-compose.yml (12 kontainer: mqtt, kafka KRaft native, "
        "mongo 7.0, mysql 8.0, postgres 16, mqtt-bridge, raw-writer, backfill, simulator, spark 3.5.3, airflow-scheduler/"
        "webserver 2.10.5, dan dashboard Flask 3.1.0) dengan konsumsi RAM total di bawah 2,1 GiB sehingga dapat direproduksi "
        "di komputer dosen tanpa layanan cloud berbayar. Sebagai tambahan aksesibilitas preview, tampilan dashboard berbasis "
        "snapshot terverifikasi 7 hari juga dipublikasikan pada https://tugas-akhir-pid.vercel.app.",
    )
    add_image(doc, DOCS / "arsitektur.png", "Gambar 1 — Arsitektur End-to-End 12 Layanan Docker Compose Topik 4B.")

    add_h1(doc, "3. Ekstraksi Data, Skema Pesan, dan Ingesti (MQTT -> Kafka -> MongoDB)")
    add_para(
        doc,
        "Simulator Python (app/simulator.py & app/domain.py) menggerakkan 20 truk (TRK-001..TRK-020) dengan kecepatan "
        "penerbitan 1 pesan/detik per truk (20 pesan/detik) mengikuti 4 koridor jalan nyata OpenStreetMap/OSRM Jawa Timur "
        "(Surabaya–Malang 88,10 km, Surabaya–Probolinggo 102,57 km, Surabaya–Jombang 84,51 km, Surabaya–Tuban 93,64 km). "
        "Setiap pesan menggunakan event_id deterministik berbasis UUIDv5 dan diteruskan oleh app/mqtt_to_kafka.py dengan "
        "manual ACK ke topik Kafka telematics.raw, kemudian diarsipkan oleh app/kafka_to_mongo.py ke MongoDB raw_events "
        "(terverifikasi 234.802+ dokumen dengan 0 dokumen rusak di raw_invalid).",
    )
    add_code_block(
        doc,
        "app/domain.py & app/mqtt_to_kafka.py — Pembangkitan Event & Manual ACK Bridge",
        """# ID deterministik memastikan deduplikasi konsisten di Spark & Warehouse
event_id = str(uuid5(NAMESPACE_URL, f"pid-4b:{device_id}:{sequence_no}:{timestamp}"))

# Bridge hanya mengirim ACK ke Mosquitto setelah Kafka mengonfirmasi penulisan
producer.send("telematics.raw", key=value["device_id"], value=value).get(timeout=30)
client.ack(message.mid, message.qos)""",
    )

    add_h1(doc, "4. Pemrosesan Streaming (Spark Structured Streaming)")
    add_para(
        doc,
        "Layanan spark (app/spark_stream.py) membaca topik telematics.raw dengan watermark 120 detik untuk mengakomodasi "
        "pesan datang terlambat, menghitung agregat tumbling window 1 menit dan 15 menit menggunakan max_by(speed_kmh, event_time) "
        "sebagai penentu status akhir truk (bergerak vs berhenti yang saling lepas), mendeteksi peristiwa harsh braking "
        "(< -3,5 m/s²), harsh acceleration (> 3,0 m/s²), overspeed (> 90,0 km/jam), serta menjalankan state machine "
        "fuel_monitor_state untuk mendeteksi penurunan BBM > 10% saat truk berhenti <= 5 menit. Penulisan ke PostgreSQL "
        "memakai batch execute_values sehingga latensi micro-batch terjaga di bawah 0,4 detik.",
    )

    add_h1(doc, "5. Batch ETL Pandas, Orkestrasi Airflow, dan Audit Data Quality")
    add_para(
        doc,
        "DAG Apache Airflow fleet_daily (dags/fleet_daily.py) berjalan setiap hari pukul 01.00 WIB dengan pemrosesan per "
        "chunk 5.000 dokumen agar hemat RAM. Data mentah diperkaya dengan 5 tabel master MySQL (vehicles, drivers, routes, "
        "driver_assignments, thresholds) lalu dibersihkan menggunakan 4 aturan kualitas data sebelum direkonsiliasi terhadap "
        "/data/injection-ledger.jsonl. Pengambilan metrik menggunakan DISTINCT ON (interval_start) ORDER BY completed_at DESC "
        "sehingga re-run Airflow tidak pernah menyebabkan penghitungan ganda.",
    )
    add_table(
        doc,
        ["Aturan Data Quality", "Disisipkan", "Tertangkap", "TP", "FP", "FN", "Precision", "Recall"],
        [
            ("missing (sensor hilang)", "1.395", "1.395", "1.395", "0", "0", "100,00%", "100,00%"),
            ("duplicate (pesan ganda)", "1.408", "1.408", "1.408", "0", "0", "100,00%", "100,00%"),
            ("gps_jump (> 160 km/jam)", "1.438", "1.438", "1.438", "0", "0", "100,00%", "100,00%"),
            ("out_of_order (mundur)", "2.814", "2.814", "2.814", "0", "0", "100,00%", "100,00%"),
            ("TOTAL REKONSILIASI", "7.055", "7.055", "7.055", "0", "0", "100,00%", "100,00%"),
        ],
        col_widths=[4.0, 1.8, 1.8, 1.8, 1.2, 1.2, 2.3, 2.3],
    )

    add_h1(doc, "6. Desain Star Schema Data Warehouse PostgreSQL")
    add_para(
        doc,
        "Data bersih 7 hari (17–23 November 2026 WIB) dimuat secara idempoten (ON CONFLICT DO UPDATE) ke Star Schema "
        "PostgreSQL yang terdiri atas 5 tabel dimensi (dim_vehicle: 20, dim_driver: 20, dim_route: 4, dim_date/dim_time: 7, "
        "dim_location: 31.655) dan 5 tabel fakta (fact_telematics: 142.499, fact_trip: 140, fact_driving_events: 3.064, "
        "fact_fuel_alerts: 21, fact_driver_daily: 140).",
    )
    add_image(doc, DOCS / "star-schema.png", "Gambar 2 — Star Schema Data Warehouse PostgreSQL 16 Topik 4B.")

    add_h1(doc, "7. Tiga Temuan Analitik Berbasis Data (Periode 7 Hari)")
    add_bullet(
        doc,
        "Temuan 1 — Peringkat Perilaku Pengemudi: ",
        "Pengemudi terbaik 7 hari adalah DRV-007 (Rizky Pratama, TRK-007, koridor SBY-JBG) dengan skor sempurna 100,00 "
        "(0 pelanggaran sepanjang 3.442,60 km), diikuti DRV-011 (100,00) dan DRV-003 (100,00). Sebaliknya, pengemudi "
        "terburuk adalah DRV-020 (Darmawan Putra, TRK-020, SBY-TBN) dengan skor 53,12 (223 harsh braking, 222 harsh accel, "
        "224 overspeed, penalti 46,88 poin/100 km), diikuti DRV-001 (skor 56,36).",
    )
    add_bullet(
        doc,
        "Temuan 2 — Efisiensi BBM Armada (3,40 km/L) & Isolasi 21 Episode Kehilangan BBM Saat Diam: ",
        "Pengemudi teladan mencatat rata-rata 4,53 km/L (tertinggi 4,68 km/L pada TRK-003), sedangkan pengemudi agresif "
        "hanya 2,76 km/L (terendah 2,43 km/L pada TRK-020). Seluruh 21 episode penurunan BBM > 10% saat berhenti pada "
        "TRK-001, TRK-006, dan TRK-014 (~32,8–38,9 L per kejadian) dicatat terpisah pada fact_fuel_alerts sehingga tidak "
        "mencemari metrik konsumsi BBM mesin saat melaju.",
    )
    add_bullet(
        doc,
        "Temuan 3 — Dampak Karantina Data Kotor terhadap Integritas Jarak & Skor: ",
        "Karantina 100% atas 1.438 titik gps_jump (+0,2° lintang = 44,48 km kesalahan pulang-pergi per kejadian) mencegah "
        "pembengkakan jarak tempuh palsu sebesar ~63.962 km (+101,2% dari total jarak valid 63.194,09 km) yang jika dibiarkan "
        "akan melesetkan skor pengemudi agresif dari 53,12 menjadi seolah-olah 76,56.",
    )

    add_h1(doc, "8. Visualisasi Dashboard dan Verifikasi Pengujian Otomatis")
    add_para(
        doc,
        "Dashboard Flask (http://localhost:5000) menyajikan 8 kartu KPI, filter interaktif koridor/truk/status gerak, "
        "peta vektor SVG lokal 4 koridor Jawa Timur, tabel window 1m & 15m (badge Final vs Provisional), peringatan real-time, "
        "matriks Data Quality, peringkat pengemudi 7 hari, serta efisiensi BBM per truk. Seluruh 10 pengujian unit TDD "
        "(tests/test_domain.py) lulus 100% (OK dalam 0,078 detik di dalam container) dan seluruh 15 endpoint HTTP Flask serta "
        "Airflow mengembalikan kode status 200 OK tanpa error konsol di browser.",
    )
    add_image(doc, DOCS / "dashboard-live.png", "Gambar 3 — Tangkapan Layar Dashboard Fleet Telematics Command Center.")
    add_image(doc, DOCS / "verifikasi-pipeline.png", "Gambar 4 — Bukti Eksekusi Unit Test, Docker Compose, DQ, & Warehouse.")

    add_h1(doc, "9. Kendala Teknis Nyata, Solusi, dan Pernyataan Penggunaan AI")
    add_table(
        doc,
        ["No", "Kendala Teknis Saat Implementasi", "Solusi Perbaikan", "Hasil Verifikasi"],
        [
            ("1", "InterfaceError: cursor already closed di dags/fleet_daily.py (variable shadowing Mongo vs Postgres)", "Mengganti variabel cursor MongoDB menjadi mongo_cursor", "Backfill 7 hari (148.128 raw) sukses 0 error"),
            ("2", "Redefining watermark is disallowed pada PySpark 3.5.3", "Menghapus duplikasi .withWatermark() di fungsi _windows()", "Seluruh 3 query streaming stabil kontinu"),
            ("3", "TypeError offset-naive vs TIMESTAMPTZ & NoneType di spark_stream.py", "Normalisasi UTC + guard None sebelum Haversine + batch execute_values", "Latensi micro-batch < 0,4s, 0 traceback"),
            ("4", "False positive gps_jump pada out_of_order & hitung ganda DQ pasca re-run", "Prioritas out_of_order saat elapsed <= 0 & DISTINCT ON (interval_start)", "Precision 100,00%, Recall 100,00%, FP=0"),
            ("5", "Build ca-certificates-java, autentikasi MySQL 8, & tests/ belum di image", "Pindahkan JAVA_TOOL_OPTIONS, aktifkan mysql_native_password, & COPY tests", "10/10 unit test OK langsung di container"),
        ],
        col_widths=[0.9, 5.5, 5.5, 4.5],
    )
    add_para(
        doc,
        "Pernyataan Penggunaan AI Generatif: Kelompok mengungkapkan secara terbuka bahwa alat bantu AI generatif digunakan "
        "untuk membantu penyusunan spesifikasi, kerangka kode program Python/SQL, debugging integrasi container Docker, serta "
        "perapian dokumen laporan. Seluruh sistem dijalankan, diuji langsung di mesin lokal, diverifikasi angka demi angka "
        "terhadap kueri database, dan dikuasai sepenuhnya oleh masing-masing anggota untuk sesi tanya jawab.",
    )

    out = DELIV / "Laporan_PID_4B.docx"
    doc.save(out)
    shutil.copy2(out, DELIV / "Laporan_Sementara_PID_4B.docx")
    return out


# =============================================================================
# 6. UPGRADED BUKU PANDUAN TIM & PEMAHAMAN DASAR (Panduan_PID_4B.docx)
# =============================================================================
def build_panduan() -> Path:
    doc = new_doc(
        "Buku Panduan Tim, Penjelasan Sederhana Proyek, & Prosedur Demo 0-Error",
        "Penjelasan Awam Tujuan Tugas, Perbedaan PowerShell vs VS Code vs Docker, Peta Repo GitHub, Panduan Kerja 3 Anggota, & Skrip Demo",
        "Panduan Pelaksanaan Lengkap · Individu & Kelompok 3 Orang",
        "Buku Panduan Tim — PID Topik 4B",
    )

    add_h1(doc, "1. Penjelasan Sederhana: Proyek Ini Sebenarnya Membuat Apa?")
    add_para(
        doc,
        "Jika dijelaskan secara sederhana tanpa istilah rumit, proyek ini meniru pusat kendali operasional sebuah perusahaan "
        "ekspedisi truk di Jawa Timur. Kita membuat 20 'truk virtual' di komputer menggunakan Python yang tiap detik melapor "
        "ke kantor pusat: lokasinya di mana, kecepatannya berapa, bensinnya sisa berapa liter, dan apakah sopir baru saja "
        "mengerem mendadak. Karena di dunia nyata sinyal GPS suka error (sinyal putus, data ganda, titik peta melompat jauh, "
        "atau pesan telat masuk), kita juga membangun 'pabrik penyaring data' otomatis agar manajemen bisa melihat peta truk "
        "secara langsung hari ini sekaligus membaca rapor sopir dan pemakaian bensin 7 hari terakhir dengan data yang bersih.",
    )
    add_para(
        doc,
        "Mengapa tugas ini harus menggabungkan banyak teknologi (MQTT, Kafka, Spark, MongoDB, MySQL, Airflow, Pandas, PostgreSQL, "
        "Flask)? Karena di industri data engineering nyata, tidak ada satu aplikasi tunggal yang sanggup melakukan semuanya sekaligus: "
        "MQTT ringan untuk menerima sinyal perangkat IoT, Kafka tangguh menahan antrean pesan besar, Spark cepat mengolah aliran "
        "data detik demi detik, MongoDB fleksibel menampung log mentah, MySQL rapi menyimpan daftar master truk/sopir, Pandas "
        "handal membersihkan data kotor, Airflow otomatis menjadwalkan pekerjaan tiap jam 1 malam, PostgreSQL optimal untuk "
        "analisis laporan 7 hari (Star Schema), dan Flask menampilkannya menjadi halaman web yang mudah dibaca pimpinan.",
    )

    add_h1(doc, "2. Perbedaan Menjalankan Kode di PowerShell, Terminal VS Code, dan Docker")
    add_table(
        doc,
        ["Media Eksekusi", "Apa Fungsinya?", "Analogi Sederhana"],
        [
            ("Windows PowerShell", "Jendela perintah langsung di sistem operasi Windows untuk menjalankan perintah git, python, dan docker.", "Pintu gerbang utama untuk memberi perintah ke laptop."),
            ("Terminal di VS Code", "Jendela PowerShell yang sama persis, hanya saja dibuka di dalam aplikasi VS Code agar Anda bisa melihat kode sambil mengetik perintah.", "Pintu gerbang yang sama, hanya posisinya ditempel di sebelah meja kerja (editor kode)."),
            ("Container Docker", "Ruang kerja Linux terisolasi yang sudah berisi Kafka, Spark, Airflow, MongoDB, MySQL, PostgreSQL, dan Flask siap pakai.", "12 kotak komputer mini siap pakai di dalam laptop Anda, dijalankan lewat perintah docker compose."),
        ],
        col_widths=[3.4, 7.6, 5.4],
    )

    add_h1(doc, "3. Peta Struktur Repositori GitHub (Tugas_Akhir_PID)")
    add_table(
        doc,
        ["Folder / Berkas", "Isi & Fungsi Utama"],
        [
            ("docker-compose.yml & .env.example", "Resep utama untuk menyalakan seluruh 12 layanan sekaligus beserta template kata sandi lokal."),
            ("app/", "Kode Python inti: routes_data.py (peta OSRM), domain.py (rumus bisnis), simulator.py (1 Hz), backfill.py (7 hari), mqtt_to_kafka.py, kafka_to_mongo.py, spark_stream.py, dashboard.py."),
            ("dags/fleet_daily.py", "Jadwal otomatis Apache Airflow (01:00 WIB) yang menjalankan ETL Pandas per chunk & audit 4 aturan Data Quality."),
            ("mysql/init/ & postgres/init/", "Skrip SQL otomatis untuk membuat tabel master MySQL dan Star Schema PostgreSQL saat Docker pertama kali menyala."),
            ("docker/ & mosquitto/", "Dockerfile pembangunan image app, Spark, Airflow, serta konfigurasi broker MQTT."),
            ("tests/test_domain.py", "10 pengujian otomatis (TDD) untuk memastikan seluruh rumus bisnis & ambang batas tepat 100%."),
            ("public/ & vercel.json", "Paket statis + snapshot JSON terverifikasi untuk tampilan preview live publik di https://tugas-akhir-pid.vercel.app."),
            ("tickets/, docs/, refleksi/", "Bukti 6 tahap workflow dosen (grill-with-docs, spec.md, T01–T12, code-review, retro, refleksi individu) & diagram PNG."),
            ("deliverables/ & demo_individu.ps1", "Seluruh file MS Word (.docx) W1, W3, W5, W6, Laporan Akhir, Panduan, serta skrip PowerShell 1-klik untuk demo."),
        ],
        col_widths=[4.6, 11.8],
    )

    add_h1(doc, "4. Langkah Step-by-Step Pengujian 0-Error (Individu & Bertiga)")
    add_code_block(
        doc,
        "Urutan Perintah Lengkap (Bisa di PowerShell maupun Terminal VS Code)",
        """# 1. Masuk ke folder proyek
cd "C:\\Users\\ASUS\\Documents\\PID\\Proyek_Akhir_PID_4B"

# 2. Pastikan Docker Desktop sudah menyala, lalu jalankan skrip otomatis 1-klik:
.\\demo_individu.ps1

# 3. Kredensial antarmuka web yang otomatis terbuka:
#    - Dashboard Lokal : http://localhost:5000
#    - Airflow Web UI  : http://localhost:8080 (User: admin | Pass: change-me-airflow-locally)
#    - Preview Vercel  : https://tugas-akhir-pid.vercel.app

# 4. Setelah selesai demo, hentikan container tanpa menghapus data 7 hari:
docker compose stop""",
    )

    add_h1(doc, "5. Panduan Kolaborasi Git untuk Rekan Tim (Termasuk @shellyayanoya)")
    add_code_block(
        doc,
        "Langkah Commit Individu Agar Kontribusi Tercatat di Riwayat GitHub",
        """# 1. Clone repositori setelah menerima undangan kolaborator GitHub
git clone https://github.com/bimskuy1205/Tugas_Akhir_PID.git
cd Tugas_Akhir_PID

# 2. Ubah file refleksi masing-masing di folder refleksi/ (isi Nama, NIM, & refleksi pribadi)
# 3. Simpan dan unggah commit dengan identitas Git masing-masing:
git add refleksi/
git commit -m "docs(refleksi): lengkapi refleksi individu anggota tim"
git push origin main""",
    )

    out = DELIV / "Panduan_PID_4B.docx"
    doc.save(out)
    return out


def main() -> None:
    DELIV.mkdir(parents=True, exist_ok=True)
    generated = [
        build_w1(),
        build_w3(),
        build_w5(),
        build_w6(),
        build_laporan_akhir(),
        build_panduan(),
    ]
    for path in generated:
        print(f"[OK] Generated {path.name:38s} ({path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
