from __future__ import annotations

import json
from pathlib import Path
import shutil
import urllib.request

BASE_URL = "http://localhost:5000"
ROOT = Path(__file__).resolve().parent.parent
PUBLIC_DIR = ROOT / "public"
DATA_DIR = PUBLIC_DIR / "data"
API_DIR = PUBLIC_DIR / "api"
ASSETS_DIR = PUBLIC_DIR / "assets"


def fetch_json(path: str) -> object:
    url = f"{BASE_URL}{path}"
    with urllib.request.urlopen(url, timeout=15) as response:
        if response.status != 200:
            raise RuntimeError(f"GET {url} returned HTTP {response.status}")
        return json.loads(response.read().decode("utf-8"))


def write_json(target: Path, payload: object) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    API_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    endpoints = {
        "/api/health": API_DIR / "health.json",
        "/api/summary": API_DIR / "summary.json",
        "/api/routes": DATA_DIR / "routes.json",
        "/api/latest": DATA_DIR / "latest.json",
        "/api/windows": DATA_DIR / "windows.json",
        "/api/window-kpis": DATA_DIR / "window-kpis.json",
        "/api/signatures": DATA_DIR / "signatures.json",
        "/api/fuel-alerts": DATA_DIR / "fuel-alerts.json",
        "/api/warehouse-summary": DATA_DIR / "warehouse-summary.json",
        "/api/driver-ranking": DATA_DIR / "driver-ranking.json",
        "/api/fuel-economy": DATA_DIR / "fuel-economy.json",
        "/api/dq-summary": DATA_DIR / "dq-summary.json",
    }

    for endpoint, dest in endpoints.items():
        data = fetch_json(endpoint)
        if endpoint == "/api/health" and isinstance(data, dict):
            data["mode"] = "vercel-edge-verified-snapshot"
        write_json(dest, data)
        size = len(data) if isinstance(data, (list, dict)) else 1
        print(f"[OK] {endpoint:24s} -> {dest.relative_to(ROOT)} ({size} items)")

    for img_name in ("arsitektur.png", "star-schema.png"):
        src = ROOT / "docs" / img_name
        if src.exists():
            shutil.copy2(src, ASSETS_DIR / img_name)
            print(f"[OK] Copied {src.relative_to(ROOT)} -> public/assets/{img_name}")


if __name__ == "__main__":
    main()
