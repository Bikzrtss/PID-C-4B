#!/usr/bin/env bash
set -euo pipefail

repo='bimskuy1205/Tugas_Akhir_PID'
command -v gh >/dev/null || {
  echo 'Install GitHub CLI terlebih dahulu: https://cli.github.com/'
  exit 1
}
gh auth status

create_issue() {
  local id="$1" title="$2" owner="$3" body="$4"
  local full="$id | $title"
  if gh issue list -R "$repo" --state all --limit 1000 --json title --jq '.[].title' | grep -Fx "$full" >/dev/null; then
    echo "Sudah ada: $full"
    return
  fi
  gh issue create -R "$repo" \
    --title "$full" \
    --assignee "$owner" \
    --body "$(printf '## Tujuan dan Kriteria Penerimaan\n- [ ] %s\n- [ ] Commit dan PR asli dari akun pemilik (%s).\n- [ ] Review silang sebelum issue ditutup.\n\n**Estimasi beban kerja:** 10 poin (total 30 poin / anggota).\n**Status:** Pekerjaan finalisasi lanjutan, bukan klaim kontribusi lampau.' "$body" "$owner")"
}

create_issue F01 'Audit integrasi Docker Compose dan bukti run VS Code' bimskuy1205 'Clone bersih, docker compose ps -a (12 persisten + 2 one-shot exit 0), health API, log, dan 7 screenshot asli terminal VS Code di docs/evidence/.'
create_issue F02 'Finalisasi laporan akhir dan konsistensi rubrik' bimskuy1205 'Sinkronkan laporan.md dan Google Docs; konfirmasi NIM ketiga anggota, data snapshot 17-23 Nov 2026, jumlah layanan/endpoint akurat, dan disclosure AI.'
create_issue F03 'Rekam video demo maksimal 5 menit dan finalisasi pengumpulan' bimskuy1205 'Rekam alur end-to-end dari terminal VS Code sampai dashboard lokal, unggah Unlisted, ganti placeholder di video-demo.link, dan finalisasi refleksi pribadi.'
create_issue F04 'Uji master data, star schema dan analitik 7 hari' shellyayanoya 'Tambah validasi SQL untuk 5 tabel master MySQL dan 10 tabel Star Schema PostgreSQL (20 perangkat, 7 tanggal, ranking pengemudi, km/L); simpan output aktual dan PR.'
create_issue F05 'Validasi Spark window dan kasus batas signature' shellyayanoya 'Uji tumbling window 1/15 menit (watermark 120s), kasus batas positif/negatif harsh braking (-3.5), harsh accel (3.0), overspeed (90.0), dan penurunan BBM >10%; lampirkan bukti streaming.'
create_issue F06 'Finalisasi PPT presentasi dan refleksi individu' shellyayanoya 'Perbarui slides.pdf agar konsisten dengan 3 temuan aktual 7 hari dan narasi demo, serta lengkapi refleksi pribadi (Shelly Pasaribu) dari akun GitHub sendiri.'
create_issue F07 'Uji independen ETL Pandas dan rekonsiliasi data quality' vychoophy 'Uji fixture 4 gangguan (missing, duplicate, gps_jump, out_of_order), verifikasi TP/FP/FN/Precision/Recall, dan uji rerun idempoten; simpan bukti dan PR.'
create_issue F08 'Validasi Airflow DAG dan pemuatan historis berulang' vychoophy 'Buktikan eksekusi manual/terjadwal DAG fleet_daily (Asia/Jakarta) berstatus success di UI Airflow serta buktikan idempotensi re-run 7 tanggal.'
create_issue F09 'Uji dashboard lokal, API dan refleksi individu' vychoophy 'Smoke test 13 endpoint API + halaman utama pada http://localhost:5000, verifikasi peta 20 truk & historis 7 hari, serta lengkapi refleksi pribadi (Vico Andhika Pratama) dari akun sendiri.'

echo ""
echo "=== Daftar GitHub Issues Terbuka ($repo) ==="
gh issue list -R "$repo" --state open
