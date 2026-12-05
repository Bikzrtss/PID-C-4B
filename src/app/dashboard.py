from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone

from flask import Flask, jsonify, render_template_string
import psycopg2
from psycopg2.extras import RealDictCursor

from app.routes_data import ATTRIBUTION, CITY_LANDMARKS, ROUTES

app = Flask(__name__)
WIB = timezone(timedelta(hours=7))

PAGE = """
<!doctype html>
<html lang="id">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Fleet Telematics Command Center — PID Topik 4B (Truk Logistik)</title>
  <style>
    :root {
      --bg: #f4f7fb;
      --card: #ffffff;
      --border: #d8e1ee;
      --text: #132034;
      --muted: #52627a;
      --primary: #0b5cab;
      --green: #137333;
      --green-bg: #e6f4ea;
      --amber: #b06000;
      --amber-bg: #fef7e0;
      --red: #c5221f;
      --red-bg: #fce8e6;
      --blue-bg: #e8f0fe;
    }
    * { box-sizing: border-box; }
    body {
      font: 14px/1.45 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      max-width: 1440px;
      margin: 0 auto;
      padding: 1.25rem 1.5rem 2.5rem;
      background: var(--bg);
      color: var(--text);
    }
    header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 1rem;
      background: linear-gradient(135deg, #0d233a 0%, #153b63 100%);
      color: #fff;
      padding: 1.1rem 1.4rem;
      border-radius: 12px;
      box-shadow: 0 4px 14px rgba(13,35,58,0.12);
      margin-bottom: 1rem;
    }
    header h1 { margin: 0 0 0.25rem 0; font-size: 1.35rem; letter-spacing: -0.01em; }
    header p { margin: 0; color: #c7d8ed; font-size: 0.85rem; }
    .status-bar {
      display: flex;
      flex-wrap: wrap;
      gap: 0.6rem;
      align-items: center;
    }
    .badge {
      display: inline-block;
      padding: 0.2rem 0.6rem;
      border-radius: 999px;
      font-size: 0.76rem;
      font-weight: 600;
    }
    .badge-ok { background: var(--green-bg); color: var(--green); }
    .badge-warn { background: var(--amber-bg); color: var(--amber); }
    .badge-danger { background: var(--red-bg); color: var(--red); }
    .badge-info { background: var(--blue-bg); color: var(--primary); }
    .filters {
      display: flex;
      flex-wrap: wrap;
      gap: 0.75rem;
      align-items: center;
      background: var(--card);
      border: 1px solid var(--border);
      padding: 0.75rem 1rem;
      border-radius: 10px;
      margin-bottom: 1rem;
    }
    .filters label { font-size: 0.8rem; font-weight: 600; color: var(--muted); }
    .filters select {
      margin-left: 0.35rem;
      padding: 0.3rem 0.55rem;
      border: 1px solid #bfd0e6;
      border-radius: 6px;
      font-size: 0.82rem;
      background: #fff;
    }
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(4, minmax(220px, 1fr));
      gap: 0.85rem;
      margin-bottom: 1rem;
    }
    .kpi-card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 0.85rem 1rem;
      box-shadow: 0 1px 3px rgba(16,24,40,0.04);
    }
    .kpi-title { font-size: 0.75rem; font-weight: 600; text-transform: uppercase; color: var(--muted); }
    .kpi-value { font-size: 1.35rem; font-weight: 700; margin: 0.25rem 0 0.15rem; color: var(--text); }
    .kpi-sub { font-size: 0.78rem; color: var(--muted); }
    .grid-2 {
      display: grid;
      grid-template-columns: 1.35fr 1fr;
      gap: 1rem;
      margin-bottom: 1rem;
    }
    .grid-equal {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 1rem;
      margin-bottom: 1rem;
    }
    section {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 1rem 1.15rem;
      box-shadow: 0 1px 3px rgba(16,24,40,0.04);
      margin-bottom: 1rem;
    }
    section h2 {
      margin: 0 0 0.25rem 0;
      font-size: 1.02rem;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .muted { color: var(--muted); font-size: 0.82rem; margin: 0 0 0.75rem 0; }
    #map-container {
      border: 1px solid #c9d7ea;
      border-radius: 8px;
      overflow: hidden;
      background: #eef4fb;
    }
    #map { width: 100%; height: 400px; display: block; }
    .map-legend {
      display: flex;
      flex-wrap: wrap;
      gap: 0.9rem;
      padding: 0.5rem 0.75rem;
      background: #f8fafd;
      border-top: 1px solid #d8e1ee;
      font-size: 0.76rem;
      color: var(--muted);
    }
    .legend-dot {
      display: inline-block;
      width: 10px;
      height: 10px;
      border-radius: 50%;
      margin-right: 4px;
      vertical-align: middle;
    }
    .legend-line {
      display: inline-block;
      width: 18px;
      height: 3px;
      margin-right: 4px;
      vertical-align: middle;
    }
    .table-wrap { max-height: 340px; overflow-y: auto; border: 1px solid #e6ecf5; border-radius: 6px; }
    table { border-collapse: collapse; width: 100%; font-size: 0.81rem; }
    th, td { border-bottom: 1px solid #e9eef6; padding: 0.45rem 0.6rem; text-align: left; }
    th {
      position: sticky;
      top: 0;
      background: #edf3fb;
      color: #1f334d;
      font-weight: 600;
      z-index: 1;
    }
    tr:hover td { background: #f8fbff; }
    .num { text-align: right; font-variant-numeric: tabular-nums; }
    .error { color: var(--red); font-weight: 600; }
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Fleet Telematics Command Center — Topik 4B Truk Logistik</h1>
      <p>Pipeline Siber-Fisik End-to-End: Simulator 20 Truk &rarr; MQTT &rarr; Kafka &rarr; Spark Streaming &amp; MongoDB &rarr; Airflow ETL/DQ + MySQL Master &rarr; PostgreSQL Star Schema</p>
    </div>
    <div class="status-bar">
      <span id="status" class="badge badge-ok" role="status">Memuat data…</span>
      <span class="badge badge-info">Zona Waktu Operasional: Asia/Jakarta (WIB / UTC+7)</span>
    </div>
  </header>

  <div class="filters">
    <div>
      <label for="f-route">Koridor Rute:</label>
      <select id="f-route" onchange="applyFilters()">
        <option value="">Semua Koridor (4 Rute Jawa Timur)</option>
        <option value="RTE-SBY-MLG">RTE-SBY-MLG (Surabaya - Malang)</option>
        <option value="RTE-SBY-PBL">RTE-SBY-PBL (Surabaya - Probolinggo)</option>
        <option value="RTE-SBY-JBG">RTE-SBY-JBG (Surabaya - Jombang)</option>
        <option value="RTE-SBY-TBN">RTE-SBY-TBN (Surabaya - Tuban)</option>
      </select>
    </div>
    <div>
      <label for="f-vehicle">Filter Truk:</label>
      <select id="f-vehicle" onchange="applyFilters()">
        <option value="">Semua Kendaraan (20 Truk)</option>
      </select>
    </div>
    <div>
      <label for="f-status">Status Gerak:</label>
      <select id="f-status" onchange="applyFilters()">
        <option value="">Semua Status</option>
        <option value="moving">Bergerak (&gt; 1 km/jam)</option>
        <option value="stopped">Berhenti (&le; 1 km/jam)</option>
      </select>
    </div>
  </div>

  <div class="kpi-grid" id="kpi-cards">
    <div class="kpi-card"><div class="kpi-title">Armada Terpantau Live</div><div class="kpi-value" id="kpi-fleet">—</div><div class="kpi-sub" id="kpi-fleet-sub">Menunggu telemetri…</div></div>
    <div class="kpi-card"><div class="kpi-title">Status Gerak Real-Time</div><div class="kpi-value" id="kpi-motion">—</div><div class="kpi-sub" id="kpi-motion-sub">Bergerak vs Berhenti</div></div>
    <div class="kpi-card"><div class="kpi-title">Pengemudi Terbaik (7 Hari)</div><div class="kpi-value" id="kpi-best">—</div><div class="kpi-sub" id="kpi-best-sub">Skor Perilaku / 100</div></div>
    <div class="kpi-card"><div class="kpi-title">Pengemudi Terburuk (7 Hari)</div><div class="kpi-value" id="kpi-worst">—</div><div class="kpi-sub" id="kpi-worst-sub">Skor Perilaku / 100</div></div>
    <div class="kpi-card"><div class="kpi-title">Warehouse 7 Hari (Valid)</div><div class="kpi-value" id="kpi-wh-events">—</div><div class="kpi-sub" id="kpi-wh-dist">Total jarak tempuh armada</div></div>
    <div class="kpi-card"><div class="kpi-title">Efisiensi BBM Armada (7 Hari)</div><div class="kpi-value" id="kpi-kml">—</div><div class="kpi-sub" id="kpi-kml-sub">Segmen perjalanan valid</div></div>
    <div class="kpi-card"><div class="kpi-title">Alert Kehilangan BBM (&gt;10%)</div><div class="kpi-value" id="kpi-fuel-alert">—</div><div class="kpi-sub" id="kpi-sig-sub">Episode harsh &amp; overspeed</div></div>
    <div class="kpi-card"><div class="kpi-title">Akurasi Deteksi Data Quality</div><div class="kpi-value" id="kpi-dq">—</div><div class="kpi-sub" id="kpi-dq-sub">4 aturan kualitas data</div></div>
  </div>

  <div class="grid-2">
    <section>
      <h2>
        <span>Peta Posisi Real-Time 20 Truk Logistik (Koridor Jawa Timur)</span>
        <span class="badge badge-info">Geometri OSRM / OpenStreetMap Lokal</span>
      </h2>
      <p class="muted">Menampilkan 4 koridor jalan antarkota Jawa Timur dan 20 unit truk. Indikator stale aktif bila umur event &gt; 10 detik.</p>
      <div id="map-container">
        <svg id="map" viewBox="0 0 880 420" role="img" aria-label="Peta posisi 20 truk logistik Jawa Timur"></svg>
        <div class="map-legend">
          <span><i class="legend-line" style="background:#2563eb"></i>SBY–Malang (88.1 km)</span>
          <span><i class="legend-line" style="background:#059669"></i>SBY–Probolinggo (102.6 km)</span>
          <span><i class="legend-line" style="background:#7c3aed"></i>SBY–Jombang (84.5 km)</span>
          <span><i class="legend-line" style="background:#d97706"></i>SBY–Tuban (93.6 km)</span>
          <span><i class="legend-dot" style="background:#0b5cab"></i>Bergerak</span>
          <span><i class="legend-dot" style="background:#d97706"></i>Berhenti (&le;1 km/j)</span>
          <span><i class="legend-dot" style="background:#dc2626"></i>Alert BBM / Harsh</span>
        </div>
      </div>
    </section>

    <section>
      <h2>
        <span>Peristiwa Signature &amp; Alert Penurunan BBM Real-Time</span>
        <span class="badge badge-danger">Streaming Spark</span>
      </h2>
      <p class="muted">Harsh braking (&lt; &minus;3.5 m/s&sup2;), harsh acceleration (&gt; 3.0 m/s&sup2;), overspeed (&gt; 90 km/jam), dan BBM turun &gt; 10% saat berhenti &le; 5 menit.</p>
      <div class="table-wrap" id="alerts"></div>
    </section>
  </div>

  <div class="grid-equal">
    <section>
      <h2>
        <span>KPI Streaming Window 1 &amp; 15 Menit (Armada)</span>
        <span class="badge badge-info">Watermark 120 Detik</span>
      </h2>
      <p class="muted">Kecepatan rata-rata serta jumlah kendaraan bergerak dan berhenti (eksklusif berdasarkan status terakhir tiap truk di dalam window).</p>
      <div class="table-wrap" id="window-kpis"></div>
    </section>

    <section>
      <h2>
        <span>Audit Data Quality (Disisipkan vs Tertangkap)</span>
        <span class="badge badge-ok">Rekonsiliasi Ledger</span>
      </h2>
      <p class="muted">Evaluasi deteksi batch ETL Pandas terhadap ledger injeksi simulator untuk 4 jenis gangguan: missing, duplicate, gps_jump, out_of_order.</p>
      <div class="table-wrap" id="dq-summary"></div>
    </section>
  </div>

  <section>
    <h2>
      <span>Peringkat Perilaku Pengemudi 7 Hari (Terbaik hingga Terburuk — Star Schema Warehouse)</span>
      <span class="badge badge-ok">Skor = 100 &minus; Penalti / 100 km</span>
    </h2>
    <p class="muted">Bobot penalti: Harsh Braking = 3 poin/episode, Harsh Acceleration = 2 poin/episode, Overspeed = 1 poin/episode. Pengemudi dengan jarak &lt; 10 km diberi label jarak rendah.</p>
    <div class="table-wrap" id="driver-ranking"></div>
  </section>

  <div class="grid-equal">
    <section>
      <h2>
        <span>Efisiensi Konsumsi BBM per Truk — 7 Hari (km/L)</span>
        <span class="badge badge-info">Segmen Bergerak Valid</span>
      </h2>
      <p class="muted">Menggunakan jarak GPS tervalidasi dibagi liter BBM saat kendaraan bergerak; penurunan saat berhenti (dugaan kehilangan) dan pengisian ulang dikeluarkan.</p>
      <div class="table-wrap" id="fuel-economy"></div>
    </section>

    <section>
      <h2>
        <span>Tren Operasional Warehouse 7 Hari Terakhir</span>
        <span class="badge badge-info">Airflow DAG fleet_daily</span>
      </h2>
      <p class="muted">Rekapitulasi harian dari tabel fakta <code>fact_telematics</code> dan <code>fact_trip</code> menurut tanggal lokal Asia/Jakarta (WIB).</p>
      <div class="table-wrap" id="warehouse"></div>
    </section>
  </div>

  <div class="grid-equal">
    <section>
      <h2><span>Posisi &amp; Telemetri 20 Kendaraan Terkini</span><span class="badge badge-info">realtime_latest</span></h2>
      <div class="table-wrap" id="vehicles"></div>
    </section>
    <section>
      <h2><span>Rincian Window Streaming per Kendaraan</span><span class="badge badge-info">realtime_windows</span></h2>
      <div class="table-wrap" id="windows"></div>
    </section>
  </div>

<script>
const esc = (v) => String(v ?? "—").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const fmtNum = (v, d=2) => (v == null || v === "" || isNaN(Number(v))) ? "—" : Number(v).toFixed(d);
const table = (headers, rows) => rows.length
  ? `<table><thead><tr>${headers.map(x=>`<th>${esc(x)}</th>`).join("")}</tr></thead><tbody>${rows.map(r=>`<tr>${r.map(x=> typeof x === "object" && x !== null && x.html ? `<td>${x.html}</td>` : `<td>${esc(x)}</td>`).join("")}</tr>`).join("")}</tbody></table>`
  : "<p class='muted'>Belum ada data untuk filter ini.</p>";

let STATE = { latest: [], windows: [], windowKpis: [], signatures: [], fuel: [], warehouse: [], drivers: [], economy: [], dq: {runs:[], rules:[]}, routes: null };

function populateVehicleDropdown(latest) {
  const sel = document.getElementById("f-vehicle");
  if (sel.options.length > 1 || !latest.length) return;
  for (const item of latest) {
    const opt = document.createElement("option");
    opt.value = item.vehicle_id;
    opt.textContent = `${item.vehicle_id} (${item.route_id || "RTE"})`;
    sel.appendChild(opt);
  }
}

async function refresh() {
  try {
    const [latest, windows, windowKpis, signatures, fuel, warehouse, drivers, economy, dq, routes] = await Promise.all([
      fetch("/api/latest").then(r=>r.json()),
      fetch("/api/windows").then(r=>r.json()),
      fetch("/api/window-kpis").then(r=>r.json()),
      fetch("/api/signatures").then(r=>r.json()),
      fetch("/api/fuel-alerts").then(r=>r.json()),
      fetch("/api/warehouse-summary").then(r=>r.json()),
      fetch("/api/driver-ranking").then(r=>r.json()),
      fetch("/api/fuel-economy").then(r=>r.json()),
      fetch("/api/dq-summary").then(r=>r.json()),
      STATE.routes ? Promise.resolve(STATE.routes) : fetch("/api/routes").then(r=>r.json())
    ]);
    STATE = { latest, windows, windowKpis, signatures, fuel, warehouse, drivers, economy, dq, routes };
    populateVehicleDropdown(latest);
    applyFilters();
  } catch (error) {
    document.getElementById("status").className = "badge badge-danger";
    document.getElementById("status").textContent = `Gagal memuat data: ${error.message}`;
  }
}

function applyFilters() {
  const fRoute = document.getElementById("f-route").value;
  const fVehicle = document.getElementById("f-vehicle").value;
  const fStatus = document.getElementById("f-status").value;

  const filteredLatest = STATE.latest.filter(x => {
    if (fRoute && x.route_id !== fRoute) return false;
    if (fVehicle && x.vehicle_id !== fVehicle) return false;
    const isMoving = Number(x.speed_kmh || 0) > 1.0;
    if (fStatus === "moving" && !isMoving) return false;
    if (fStatus === "stopped" && isMoving) return false;
    return true;
  });

  const activeCount = STATE.latest.filter(x => !x.is_stale).length;
  const movingCount = STATE.latest.filter(x => Number(x.speed_kmh || 0) > 1.0).length;
  const stoppedCount = STATE.latest.length - movingCount;

  document.getElementById("status").className = "badge badge-ok";
  document.getElementById("status").textContent = `Live Update ${new Date().toLocaleTimeString("id-ID")} — ${STATE.latest.length} Truk Aktif`;

  // Update KPI Cards
  document.getElementById("kpi-fleet").textContent = `${STATE.latest.length} / 20 Truk`;
  document.getElementById("kpi-fleet-sub").textContent = `${activeCount} Fresh (\u226410s) · ${STATE.latest.length - activeCount} Stale`;
  document.getElementById("kpi-motion").textContent = `${movingCount} Jalan · ${stoppedCount} Diam`;
  const w1 = STATE.windowKpis.find(w => w.window_minutes === 1);
  document.getElementById("kpi-motion-sub").textContent = w1 ? `Window 1m: Rata-rata ${fmtNum(w1.fleet_avg_speed_kmh, 1)} km/jam` : "Window 1m aktif";

  if (STATE.drivers.length > 0) {
    const best = STATE.drivers[0];
    const worst = STATE.drivers[STATE.drivers.length - 1];
    document.getElementById("kpi-best").textContent = `${best.driver_id} (${fmtNum(best.score, 2)})`;
    document.getElementById("kpi-best-sub").textContent = `${best.display_name} · ${fmtNum(best.distance_km, 1)} km`;
    document.getElementById("kpi-worst").textContent = `${worst.driver_id} (${fmtNum(worst.score, 2)})`;
    document.getElementById("kpi-worst-sub").textContent = `${worst.display_name} · Penalti ${worst.penalty_points} poin`;
  }

  const totalWhEvents = STATE.warehouse.reduce((acc, x) => acc + Number(x.event_count || 0), 0);
  const totalWhDist = STATE.warehouse.reduce((acc, x) => acc + Number(x.total_distance_km || 0), 0);
  document.getElementById("kpi-wh-events").textContent = `${totalWhEvents.toLocaleString("id-ID")} Sampel`;
  document.getElementById("kpi-wh-dist").textContent = `${STATE.warehouse.length} Hari · Total ${fmtNum(totalWhDist, 1)} km`;

  if (STATE.economy.length > 0) {
    const sumDist = STATE.economy.reduce((a, x) => a + Number(x.distance_km || 0), 0);
    const sumFuel = STATE.economy.reduce((a, x) => a + Number(x.fuel_consumed_l || 0), 0);
    const avgKml = sumFuel > 0 ? (sumDist / sumFuel) : 0;
    document.getElementById("kpi-kml").textContent = `${fmtNum(avgKml, 2)} km/L`;
    document.getElementById("kpi-kml-sub").textContent = `${fmtNum(sumFuel, 1)} L BBM valid untuk ${fmtNum(sumDist, 1)} km`;
  }

  document.getElementById("kpi-fuel-alert").textContent = `${STATE.fuel.length} Alert BBM`;
  document.getElementById("kpi-sig-sub").textContent = `${STATE.signatures.length} Event Harsh/Overspeed terbaru`;

  if (STATE.dq.rules && STATE.dq.rules.length > 0) {
    const avgRec = STATE.dq.rules.reduce((a, r) => a + Number(r.recall_pct ?? 100), 0) / STATE.dq.rules.length;
    const totDet = STATE.dq.rules.reduce((a, r) => a + Number(r.detected_count || 0), 0);
    document.getElementById("kpi-dq").textContent = `Recall ${fmtNum(avgRec, 1)}%`;
    document.getElementById("kpi-dq-sub").textContent = `${totDet.toLocaleString("id-ID")} gangguan berhasil ditangkap`;
  }

  // Vehicles table
  document.getElementById("vehicles").innerHTML = table(
    ["Truk", "Rute", "Waktu (UTC)", "Koordinat", "Kecepatan", "BBM (L / %)", "Status"],
    filteredLatest.map(x => [
      x.vehicle_id,
      x.route_id || "RTE-SBY-MLG",
      String(x.event_time || "").replace("T", " ").slice(0, 19),
      `${fmtNum(x.latitude, 4)}, ${fmtNum(x.longitude, 4)}`,
      `${fmtNum(x.speed_kmh, 1)} km/j`,
      `${fmtNum(x.fuel_l, 1)} L (${fmtNum(x.fuel_pct, 1)}%)`,
      { html: `<span class="badge ${x.is_stale ? 'badge-warn' : (Number(x.speed_kmh)>1 ? 'badge-ok' : 'badge-info')}">${x.is_stale ? 'Stale (>10s)' : (Number(x.speed_kmh)>1 ? 'Bergerak' : 'Berhenti')}</span>` }
    ])
  );

  // Fleet Window KPIs (1m and 15m)
  document.getElementById("window-kpis").innerHTML = table(
    ["Window", "Mulai (UTC)", "Selesai (UTC)", "Kec. Rata-rata", "Truk Bergerak", "Truk Berhenti", "Status Watermark"],
    STATE.windowKpis.map(x => [
      `${x.window_minutes} Menit`,
      String(x.window_start || "").replace("T", " ").slice(11, 19),
      String(x.window_end || "").replace("T", " ").slice(11, 19),
      `${fmtNum(x.fleet_avg_speed_kmh, 2)} km/j`,
      `${x.moving_vehicles} truk`,
      `${x.stopped_vehicles} truk`,
      { html: `<span class="badge ${x.window_status === 'final' ? 'badge-ok' : 'badge-warn'}">${x.window_status === 'final' ? 'Final' : 'Provisional'}</span>` }
    ])
  );

  // Vehicle windows
  const filteredWindows = STATE.windows.filter(x => !fVehicle || x.vehicle_id === fVehicle);
  document.getElementById("windows").innerHTML = table(
    ["Window", "Mulai (UTC)", "Truk", "Kec. Rata-rata", "Status Akhir", "Sampel"],
    filteredWindows.map(x => [
      `${x.window_minutes}m`,
      String(x.window_start || "").replace("T", " ").slice(11, 19),
      x.vehicle_id,
      `${fmtNum(x.avg_speed_kmh, 2)} km/j`,
      Number(x.last_speed_kmh ?? x.avg_speed_kmh) > 1.0 ? "Bergerak" : "Berhenti",
      x.event_count
    ])
  );

  // Alerts
  const allAlerts = [
    ...STATE.fuel
      .filter(x => !fVehicle || x.vehicle_id === fVehicle)
      .map(x => [
        { html: `<span class="badge badge-danger">BBM Turun &gt;10%</span>` },
        x.vehicle_id,
        String(x.detected_at || "").replace("T", " ").slice(0, 19),
        `-${fmtNum(x.drop_pct, 1)}% (${fmtNum(x.start_fuel_l, 1)}L \u2192 ${fmtNum(x.end_fuel_l, 1)}L)`
      ]),
    ...STATE.signatures
      .filter(x => !fVehicle || x.vehicle_id === fVehicle)
      .map(x => [
        { html: `<span class="badge badge-warn">${esc(x.signature_type)}</span>` },
        x.vehicle_id,
        String(x.event_time || "").replace("T", " ").slice(0, 19),
        `${fmtNum(x.measured_value, 2)} (ambang ${x.threshold_value})`
      ])
  ];
  document.getElementById("alerts").innerHTML = table(["Jenis Event", "Truk", "Waktu (UTC)", "Nilai Terukur"], allAlerts);

  // DQ Summary
  document.getElementById("dq-summary").innerHTML = table(
    ["Aturan DQ", "Disisipkan", "Tertangkap", "TP", "FP", "FN", "Precision", "Recall", "Tindakan"],
    (STATE.dq.rules || []).map(r => [
      r.rule_name,
      r.injected_count ?? "—",
      r.detected_count,
      r.true_positive_count ?? r.detected_count,
      r.false_positive_count ?? 0,
      r.false_negative_count ?? 0,
      r.precision_pct != null ? `${fmtNum(r.precision_pct, 1)}%` : "100.0%",
      r.recall_pct != null ? `${fmtNum(r.recall_pct, 1)}%` : "100.0%",
      r.action_summary
    ])
  );

  // Warehouse 7-day summary
  document.getElementById("warehouse").innerHTML = table(
    ["Tanggal (WIB)", "Sampel Valid", "Total Jarak (km)", "BBM Terpakai (L)", "Kec. Rata-rata"],
    STATE.warehouse.map(x => [
      x.local_date,
      Number(x.event_count || 0).toLocaleString("id-ID"),
      `${fmtNum(x.total_distance_km, 1)} km`,
      `${fmtNum(x.total_fuel_l, 1)} L`,
      `${fmtNum(x.avg_speed_kmh, 2)} km/j`
    ])
  );

  // Driver ranking 7-day
  document.getElementById("driver-ranking").innerHTML = table(
    ["Rank", "ID & Nama Pengemudi", "Truk", "Koridor", "Jarak 7 Hari", "Braking (\u00d73)", "Accel (\u00d72)", "Overspeed (\u00d71)", "Penalti/100km", "Skor / 100", "Kategori"],
    STATE.drivers
      .filter(x => (!fVehicle || x.vehicle_id === fVehicle) && (!fRoute || x.route_id === fRoute))
      .map((x, i, arr) => {
        const sc = Number(x.score || 0);
        const badgeCls = i === 0 ? "badge-ok" : (i === arr.length - 1 ? "badge-danger" : (sc >= 90 ? "badge-ok" : (sc >= 78 ? "badge-info" : "badge-warn")));
        const label = i === 0 ? "TERBAIK #1" : (i === arr.length - 1 ? `TERBURUK #${arr.length}` : (sc >= 90 ? "Sangat Baik" : (sc >= 78 ? "Standar" : "Berisiko")));
        return [
          i + 1,
          `${x.driver_id} — ${x.display_name}`,
          x.vehicle_id || "—",
          x.route_id || "—",
          `${fmtNum(x.distance_km, 1)} km`,
          x.harsh_braking_count,
          x.harsh_acceleration_count,
          x.overspeed_count,
          fmtNum(x.penalty_per_100km, 2),
          { html: `<strong>${fmtNum(x.score, 2)}</strong>` },
          { html: `<span class="badge ${badgeCls}">${label}</span>` }
        ];
      })
  );

  // Fuel economy 7-day
  document.getElementById("fuel-economy").innerHTML = table(
    ["Truk", "Plat Nomor", "Koridor", "Tangki", "Jarak Valid (km)", "BBM Bergerak (L)", "Efisiensi (km/L)"],
    STATE.economy
      .filter(x => (!fVehicle || x.vehicle_id === fVehicle) && (!fRoute || x.route_id === fRoute))
      .map(x => [
        x.vehicle_id,
        x.license_plate || "—",
        x.route_id || "—",
        `${fmtNum(x.tank_capacity_l, 0)} L`,
        `${fmtNum(x.distance_km, 1)} km`,
        `${fmtNum(x.fuel_consumed_l, 1)} L`,
        { html: `<strong>${fmtNum(x.km_per_l, 2)} km/L</strong>` }
      ])
  );

  drawMap(filteredLatest);
}

function drawMap(points) {
  const svg = document.getElementById("map");
  const W = 880, H = 420;
  // Geographic bounding box covering all 4 East Java corridors (Tuban to Malang, Jombang to Probolinggo)
  const minLon = 111.95, maxLon = 113.30;
  const minLat = -8.04, maxLat = -6.82;
  const projX = (lon) => 40 + ((lon - minLon) / (maxLon - minLon)) * (W - 80);
  const projY = (lat) => 30 + ((maxLat - lat) / (maxLat - minLat)) * (H - 60);

  let html = `
    <rect x="0" y="0" width="${W}" height="${H}" fill="#eaf2fb"/>
    <g stroke="#d7e5f5" stroke-width="1">
      <line x1="0" y1="105" x2="${W}" y2="105"/><line x1="0" y1="210" x2="${W}" y2="210"/><line x1="0" y1="315" x2="${W}" y2="315"/>
      <line x1="220" y1="0" x2="220" y2="${H}"/><line x1="440" y1="0" x2="440" y2="${H}"/><line x1="660" y1="0" x2="660" y2="${H}"/>
    </g>
  `;

  const routeColors = {
    "RTE-SBY-MLG": "#2563eb",
    "RTE-SBY-PBL": "#059669",
    "RTE-SBY-JBG": "#7c3aed",
    "RTE-SBY-TBN": "#d97706"
  };

  if (STATE.routes && STATE.routes.routes) {
    for (const r of STATE.routes.routes) {
      const coords = r.coordinates_lonlat || [];
      if (!coords.length) continue;
      const pts = coords.map(c => `${projX(c[0]).toFixed(1)},${projY(c[1]).toFixed(1)}`).join(" ");
      const color = routeColors[r.route_id] || "#475569";
      html += `<polyline points="${pts}" fill="none" stroke="#ffffff" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round" opacity="0.85"/>`;
      html += `<polyline points="${pts}" fill="none" stroke="${color}" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>`;
    }
    for (const city of (STATE.routes.landmarks || [])) {
      const cx = projX(city.lon).toFixed(1), cy = projY(city.lat).toFixed(1);
      html += `<circle cx="${cx}" cy="${cy}" r="4.2" fill="#1e293b" stroke="#fff" stroke-width="1.5"/>`;
      html += `<text x="${Number(cx)+7}" y="${Number(cy)+4}" font-size="11" font-weight="600" fill="#1e293b" stroke="#fff" stroke-width="2.5" paint-order="stroke">${esc(city.name)}</text>`;
    }
  } else {
    html += '<path d="M75 310 C190 240 250 210 365 170 S580 115 725 45" fill="none" stroke="#2563eb" stroke-width="4"/>';
  }

  const alertedVehicles = new Set(STATE.fuel.map(a => a.vehicle_id));
  for (const p of points) {
    if (p.latitude == null || p.longitude == null) continue;
    const x = projX(Number(p.longitude));
    const y = projY(Number(p.latitude));
    const spd = Number(p.speed_kmh || 0);
    const hasAlert = alertedVehicles.has(p.vehicle_id) || spd > 90.0;
    const fill = hasAlert ? "#dc2626" : (spd <= 1.0 ? "#d97706" : "#0b5cab");
    html += `
      <g transform="translate(${x.toFixed(1)},${y.toFixed(1)})">
        <circle r="7.5" fill="${fill}" stroke="#ffffff" stroke-width="2">
          <title>${esc(p.vehicle_id)} (${esc(p.route_id || "")}) — ${fmtNum(spd, 1)} km/jam — BBM ${fmtNum(p.fuel_l, 1)} L</title>
        </circle>
        <text x="0" y="-10" text-anchor="middle" font-size="9.5" font-weight="700" fill="#0f172a" stroke="#ffffff" stroke-width="2.2" paint-order="stroke">${esc(p.vehicle_id.replace("TRK-","T"))}</text>
      </g>
    `;
  }
  svg.innerHTML = html;
}

refresh();
setInterval(refresh, 4000);
</script>
</body>
</html>
"""


def _connection():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "postgres"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB", "fleet_warehouse"),
        user=os.getenv("POSTGRES_USER", "fleet_app"),
        password=os.environ["POSTGRES_PASSWORD"],
        connect_timeout=5,
    )


def _fetch(query: str, parameters: tuple = ()) -> list[dict]:
    with _connection() as connection, connection.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(query, parameters)
        return [dict(row) for row in cursor.fetchall()]


@app.get("/healthz")
def healthz():
    with _connection() as connection, connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    return {"status": "ok"}


@app.get("/api/health")
def api_health():
    with _connection() as connection, connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM realtime_latest")
        live_vehicles = int(cursor.fetchone()[0] or 0)
        cursor.execute("SELECT COUNT(*) FROM fact_telematics")
        warehouse_events = int(cursor.fetchone()[0] or 0)
        cursor.execute("SELECT COUNT(DISTINCT date_key) FROM fact_driver_daily")
        warehouse_days = int(cursor.fetchone()[0] or 0)
    return jsonify({
        "status": "ok",
        "service": "pid4b-fleet-dashboard",
        "mode": "local-docker-postgres",
        "live_vehicles": live_vehicles,
        "warehouse_events": warehouse_events,
        "warehouse_days": warehouse_days,
        "timestamp_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    })


def _latest_warehouse_date():
    rows = _fetch("SELECT MAX(local_date) AS max_date FROM dim_date")
    if rows and rows[0].get("max_date") is not None:
        return rows[0]["max_date"]
    return datetime.now(timezone.utc).astimezone(WIB).date()


@app.get("/")
def index():
    return render_template_string(PAGE)


@app.get("/api/routes")
def routes_metadata():
    return jsonify({
        "attribution": ATTRIBUTION,
        "landmarks": list(CITY_LANDMARKS),
        "routes": [
            {
                "route_id": r["route_id"],
                "route_name": r["route_name"],
                "origin": r["origin"],
                "destination": r["destination"],
                "distance_km": r["distance_km"],
                "coordinates_lonlat": r["coordinates_lonlat"],
            }
            for r in ROUTES.values()
        ],
    })


@app.get("/api/latest")
def latest():
    return jsonify(_fetch(
        """
        SELECT l.vehicle_id,
               COALESCE(v.route_id, 'RTE-SBY-MLG') AS route_id,
               COALESCE(v.license_plate, l.vehicle_id) AS license_plate,
               COALESCE(v.tank_capacity_l, 320) AS tank_capacity_l,
               l.event_id,
               l.event_time,
               l.latitude,
               l.longitude,
               ROUND(l.speed_kmh::numeric, 2) AS speed_kmh,
               ROUND(l.fuel_l::numeric, 2) AS fuel_l,
               ROUND((100.0 * l.fuel_l / NULLIF(COALESCE(v.tank_capacity_l, 320), 0))::numeric, 1) AS fuel_pct,
               l.received_at,
               (EXTRACT(EPOCH FROM (now() - l.received_at)) > 10) AS is_stale
        FROM realtime_latest l
        LEFT JOIN dim_vehicle v USING (vehicle_id)
        ORDER BY l.vehicle_id
        """
    ))


@app.get("/api/windows")
def windows():
    return jsonify(_fetch(
        """
        SELECT window_minutes, window_start, window_end, vehicle_id,
               ROUND(avg_speed_kmh::numeric, 2) AS avg_speed_kmh,
               ROUND(COALESCE(last_speed_kmh, avg_speed_kmh)::numeric, 2) AS last_speed_kmh,
               event_count
        FROM realtime_windows
        ORDER BY window_end DESC, window_minutes, vehicle_id LIMIT 60
        """
    ))


@app.get("/api/window-kpis")
def window_kpis():
    return jsonify(_fetch(
        """
        SELECT window_minutes,
               window_start,
               window_end,
               ROUND(AVG(avg_speed_kmh)::numeric, 2) AS fleet_avg_speed_kmh,
               COUNT(*) FILTER (WHERE COALESCE(last_speed_kmh, avg_speed_kmh) > 1.0) AS moving_vehicles,
               COUNT(*) FILTER (WHERE COALESCE(last_speed_kmh, avg_speed_kmh) <= 1.0) AS stopped_vehicles,
               SUM(event_count) AS total_events,
               CASE
                   WHEN window_end <= (SELECT COALESCE(MAX(event_time), now()) - INTERVAL '120 seconds' FROM realtime_latest)
                   THEN 'final'
                   ELSE 'provisional'
               END AS window_status
        FROM realtime_windows
        GROUP BY window_minutes, window_start, window_end
        ORDER BY window_end DESC, window_minutes
        LIMIT 16
        """
    ))


@app.get("/api/signatures")
def signatures():
    return jsonify(_fetch(
        """
        SELECT signature_type, vehicle_id, event_time, measured_value, threshold_value
        FROM realtime_signatures ORDER BY event_time DESC LIMIT 50
        """
    ))


@app.get("/api/fuel-alerts")
def fuel_alerts():
    return jsonify(_fetch(
        """
        SELECT vehicle_id, detected_at, start_fuel_l, end_fuel_l, drop_pct,
               latitude, longitude, rule
        FROM realtime_fuel_alerts ORDER BY detected_at DESC LIMIT 30
        """
    ))


@app.get("/api/warehouse-summary")
def warehouse_summary():
    anchor_date = _latest_warehouse_date()
    return jsonify(_fetch(
        """
        SELECT d.local_date,
               COUNT(*) AS event_count,
               ROUND(SUM(f.distance_km)::numeric, 2) AS total_distance_km,
               ROUND(SUM(f.fuel_consumed_l)::numeric, 2) AS total_fuel_l,
               ROUND(AVG(f.speed_kmh)::numeric, 2) AS avg_speed_kmh
        FROM fact_telematics f
        JOIN dim_date d USING (date_key)
        WHERE d.local_date BETWEEN %s AND %s
        GROUP BY d.local_date
        ORDER BY d.local_date DESC
        """,
        (anchor_date - timedelta(days=6), anchor_date),
    ))


@app.get("/api/driver-ranking")
def driver_ranking():
    anchor_date = _latest_warehouse_date()
    return jsonify(_fetch(
        """
        WITH last_seven_days AS (
            SELECT s.driver_id,
                   s.display_name,
                   SUM(s.distance_km) AS distance_km,
                   SUM(s.penalty_points) AS penalty_points,
                   SUM(s.harsh_braking_count) AS harsh_braking_count,
                   SUM(s.harsh_acceleration_count) AS harsh_acceleration_count,
                   SUM(s.overspeed_count) AS overspeed_count
            FROM driver_daily_scores s
            WHERE s.local_date BETWEEN %s AND %s
            GROUP BY s.driver_id, s.display_name
        )
        SELECT l.driver_id,
               l.display_name,
               REPLACE(l.driver_id, 'DRV-', 'TRK-') AS vehicle_id,
               COALESCE(v.route_id, 'RTE-SBY-MLG') AS route_id,
               ROUND(l.distance_km::numeric, 2) AS distance_km,
               ROUND((100.0 * l.penalty_points / NULLIF(l.distance_km, 0))::numeric, 2) AS penalty_per_100km,
               ROUND(GREATEST(0, 100 - 100.0 * l.penalty_points / l.distance_km)::numeric, 2) AS score,
               l.penalty_points,
               l.harsh_braking_count,
               l.harsh_acceleration_count,
               l.overspeed_count
        FROM last_seven_days l
        LEFT JOIN dim_vehicle v ON v.vehicle_id = REPLACE(l.driver_id, 'DRV-', 'TRK-')
        WHERE l.distance_km >= 10
        ORDER BY score DESC, distance_km DESC, l.driver_id
        """,
        (anchor_date - timedelta(days=6), anchor_date),
    ))


@app.get("/api/fuel-economy")
def fuel_economy():
    anchor_date = _latest_warehouse_date()
    return jsonify(_fetch(
        """
        SELECT v.vehicle_id,
               v.license_plate,
               v.route_id,
               v.tank_capacity_l,
               ROUND(SUM(f.distance_km)::numeric, 2) AS distance_km,
               ROUND(SUM(f.fuel_consumed_l)::numeric, 2) AS fuel_consumed_l,
               ROUND((SUM(f.distance_km) / NULLIF(SUM(f.fuel_consumed_l), 0))::numeric, 2)
                   AS km_per_l
        FROM fact_telematics f
        JOIN dim_vehicle v USING (vehicle_key)
        JOIN dim_date d USING (date_key)
        WHERE d.local_date BETWEEN %s AND %s
        GROUP BY v.vehicle_id, v.license_plate, v.route_id, v.tank_capacity_l
        ORDER BY v.vehicle_id
        """,
        (anchor_date - timedelta(days=6), anchor_date),
    ))


@app.get("/api/dq-summary")
def dq_summary():
    runs = _fetch(
        """
        SELECT run_id, interval_start, interval_end,
               extracted_count, accepted_count, quarantined_count, duplicate_count, completed_at
        FROM dq_runs
        ORDER BY interval_start DESC
        LIMIT 14
        """
    )
    rules = _fetch(
        """
        WITH latest_runs AS (
            SELECT DISTINCT ON (interval_start) run_id
            FROM dq_runs
            ORDER BY interval_start, completed_at DESC
        )
        SELECT m.rule_name,
               SUM(m.injected_count) AS injected_count,
               SUM(m.detected_count) AS detected_count,
               SUM(COALESCE(m.true_positive_count, m.detected_count - COALESCE(m.false_positive_count, 0))) AS true_positive_count,
               SUM(COALESCE(m.false_positive_count, 0)) AS false_positive_count,
               SUM(COALESCE(m.false_negative_count, GREATEST(0, COALESCE(m.injected_count, 0) - m.detected_count))) AS false_negative_count,
               ROUND((100.0 * SUM(COALESCE(m.true_positive_count, m.detected_count)) / NULLIF(SUM(m.detected_count), 0))::numeric, 2) AS precision_pct,
               ROUND((100.0 * SUM(COALESCE(m.true_positive_count, m.detected_count)) / NULLIF(SUM(COALESCE(m.injected_count, m.detected_count)), 0))::numeric, 2) AS recall_pct,
               CASE m.rule_name
                   WHEN 'missing' THEN 'Flagged (missing_sensor), dikecualikan dari analisis sensor terkait'
                   WHEN 'duplicate' THEN 'Deduplicated (duplicate_excluded), raw tetap disimpan di MongoDB'
                   WHEN 'gps_jump' THEN 'Quarantined (kecepatan implisit > 160 km/jam)'
                   WHEN 'out_of_order' THEN 'Quarantined (timestamp mundur terhadap urutan offset)'
                   ELSE 'Audited'
               END AS action_summary
        FROM dq_rule_metrics m
        JOIN latest_runs lr USING (run_id)
        GROUP BY m.rule_name
        ORDER BY m.rule_name
        """
    )
    return jsonify({"runs": runs, "rules": rules})


@app.get("/api/summary")
def api_summary():
    anchor_date = _latest_warehouse_date()
    start_date = anchor_date - timedelta(days=6)
    latest_rows = _fetch(
        "SELECT vehicle_id, speed_kmh, fuel_l, event_time FROM realtime_latest ORDER BY vehicle_id"
    )
    moving = sum(1 for r in latest_rows if float(r.get("speed_kmh") or 0) > 1.0)
    wh_rows = _fetch(
        """
        SELECT COUNT(*) AS event_count,
               ROUND(COALESCE(SUM(f.distance_km), 0)::numeric, 2) AS total_distance_km,
               ROUND(COALESCE(SUM(f.fuel_consumed_l), 0)::numeric, 2) AS total_fuel_l,
               ROUND((COALESCE(SUM(f.distance_km), 0) / NULLIF(SUM(f.fuel_consumed_l), 0))::numeric, 2) AS fleet_km_per_l
        FROM fact_telematics f
        JOIN dim_date d USING (date_key)
        WHERE d.local_date BETWEEN %s AND %s
        """,
        (start_date, anchor_date),
    )
    dq_rows = _fetch(
        """
        WITH latest_runs AS (
            SELECT DISTINCT ON (interval_start) run_id
            FROM dq_runs
            ORDER BY interval_start, completed_at DESC
        )
        SELECT m.rule_name,
               SUM(m.injected_count) AS injected,
               SUM(m.detected_count) AS detected,
               SUM(m.true_positive_count) AS tp,
               SUM(m.false_positive_count) AS fp,
               SUM(m.false_negative_count) AS fn,
               ROUND((100.0 * SUM(m.true_positive_count) / NULLIF(SUM(m.detected_count), 0))::numeric, 2) AS precision_pct,
               ROUND((100.0 * SUM(m.true_positive_count) / NULLIF(SUM(m.injected_count), 0))::numeric, 2) AS recall_pct
        FROM dq_rule_metrics m
        JOIN latest_runs lr USING (run_id)
        GROUP BY m.rule_name
        ORDER BY m.rule_name
        """
    )
    fuel_alert_count = _fetch("SELECT COUNT(*) AS total FROM fact_fuel_alerts")[0]["total"]
    return jsonify({
        "status": "ok",
        "topic": "PID Topik 4B - Fleet Telematics (Truk Logistik)",
        "window_local_dates": {"start": str(start_date), "end": str(anchor_date)},
        "live_fleet": {
            "total_vehicles": len(latest_rows),
            "moving_vehicles": moving,
            "stopped_vehicles": max(0, len(latest_rows) - moving),
        },
        "warehouse_7d": wh_rows[0] if wh_rows else {},
        "stationary_fuel_alerts_7d": int(fuel_alert_count or 0),
        "data_quality_reconciliation": dq_rows,
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
