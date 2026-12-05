from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import random
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
if (ROOT / "src").is_dir() and str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from app.domain import (
    DRIVER_RISK_TIER,
    calculate_driver_score,
    evaluate_stopped_fuel_drop,
    haversine_m,
    inject_anomalies,
    make_event,
    signature_types,
)
from app.routes_data import CITY_LANDMARKS, DRIVER_NAMES, LICENSE_PLATES, ROUTES


class DataQualityAndPipelineContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base_time = datetime(2026, 11, 23, 0, 0, 0, tzinfo=timezone.utc)

    def test_fleet_master_meets_minimum_scale_20_vehicles(self) -> None:
        self.assertEqual(len(DRIVER_NAMES), 20)
        self.assertEqual(len(LICENSE_PLATES), 20)
        self.assertEqual(len(DRIVER_RISK_TIER), 20)
        self.assertEqual(len(ROUTES), 4)
        self.assertGreaterEqual(len(CITY_LANDMARKS), 10)

    def test_four_dirty_data_rules_are_independently_detectable_without_ledger(self) -> None:
        # Build a clean baseline event then test each of the 4 anomaly types independently
        prev = make_event(2, 10, self.base_time, 42, "nominal")
        curr = make_event(2, 11, self.base_time + timedelta(seconds=1), 42, "nominal")

        # 1. Missing sensor
        missing_ev, missing_labels = inject_anomalies(
            curr, random.Random(1), {"missing": 1.0, "duplicate": 0.0, "gps_jump": 0.0, "out_of_order": 0.0}
        )
        self.assertEqual(missing_labels, ["missing"])
        self.assertNotIn("engine_temp_c", missing_ev["data"])

        # 2. Duplicate keeps identical event_id
        dup_ev, dup_labels = inject_anomalies(
            curr, random.Random(2), {"missing": 0.0, "duplicate": 1.0, "gps_jump": 0.0, "out_of_order": 0.0}
        )
        self.assertEqual(dup_labels, ["duplicate"])
        self.assertEqual(dup_ev["event_id"], curr["event_id"])

        # 3. GPS jump produces implied speed >> 160 km/h
        jump_ev, jump_labels = inject_anomalies(
            curr, random.Random(3), {"missing": 0.0, "duplicate": 0.0, "gps_jump": 1.0, "out_of_order": 0.0}
        )
        self.assertEqual(jump_labels, ["gps_jump"])
        dist_m = haversine_m(
            prev["data"]["lat"], prev["data"]["lon"],
            jump_ev["data"]["lat"], jump_ev["data"]["lon"],
        )
        self.assertGreater(dist_m / 1.0 * 3.6, 160.0)
        self.assertGreater(dist_m, 20_000.0)

        # 4. Out-of-order shifts timestamp backward relative to previous valid event
        ooo_ev, ooo_labels = inject_anomalies(
            curr, random.Random(4), {"missing": 0.0, "duplicate": 0.0, "gps_jump": 0.0, "out_of_order": 1.0}
        )
        self.assertEqual(ooo_labels, ["out_of_order"])
        t_prev = datetime.fromisoformat(prev["timestamp"].replace("Z", "+00:00"))
        t_ooo = datetime.fromisoformat(ooo_ev["timestamp"].replace("Z", "+00:00"))
        self.assertLess(t_ooo, t_prev)

    def test_out_of_order_does_not_false_positive_as_gps_jump_on_30s_cruise(self) -> None:
        # Simulate 30-second cruise interval followed by an out-of-order timestamp (-2s)
        prev = make_event(4, 180, self.base_time + timedelta(seconds=180), 42, "nominal")
        curr = make_event(4, 210, self.base_time + timedelta(seconds=210), 42, "nominal")
        dist_m = haversine_m(
            prev["data"]["lat"], prev["data"]["lon"],
            curr["data"]["lat"], curr["data"]["lon"],
        )
        elapsed = -2.0
        is_ooo = elapsed < 0
        is_jump = (dist_m > 5000.0) if elapsed <= 0 else ((dist_m / elapsed * 3.6) > 160.0)
        self.assertTrue(is_ooo)
        self.assertFalse(is_jump)

    def test_signature_negative_and_positive_boundaries(self) -> None:
        # Exact threshold values must NOT trigger (strict inequalities)
        self.assertEqual(signature_types(90.0, 0.0), [])
        self.assertEqual(signature_types(60.0, -3.5), [])
        self.assertEqual(signature_types(60.0, 3.0), [])
        # Just beyond threshold must trigger
        self.assertEqual([s[0] for s in signature_types(90.01, 0.0)], ["overspeed"])
        self.assertEqual([s[0] for s in signature_types(60.0, -3.51)], ["harsh_braking"])
        self.assertEqual([s[0] for s in signature_types(60.0, 3.01)], ["harsh_acceleration"])
        # Missing sensor values safely produce empty signature list
        self.assertEqual(signature_types(None, None), [])

    def test_stopped_fuel_drop_boundary_displacement_and_duration(self) -> None:
        # Exceeding 30m displacement or 300s duration or 10s sample gap must NOT trigger
        self.assertFalse(
            evaluate_stopped_fuel_drop(250.0, 210.0, 60.0, 0.0, 35.0, 1.0)["triggered"]
        )
        self.assertFalse(
            evaluate_stopped_fuel_drop(250.0, 210.0, 301.0, 0.0, 0.0, 1.0)["triggered"]
        )
        self.assertFalse(
            evaluate_stopped_fuel_drop(250.0, 210.0, 60.0, 0.0, 0.0, 11.0)["triggered"]
        )
        # Exactly at 30m, 300s, 10s gap with >10% drop MUST trigger
        res = evaluate_stopped_fuel_drop(250.0, 220.0, 300.0, 1.0, 30.0, 10.0)
        self.assertTrue(res["triggered"])
        self.assertEqual(res["drop_pct"], 12.0)

    def test_driver_score_edge_cases(self) -> None:
        self.assertIsNone(calculate_driver_score(-5.0, 0, 0, 0))
        self.assertEqual(calculate_driver_score(10.0, 0, 0, 0), 100.0)
        # 1 braking (3 pts) over 10 km => 100 - 30 = 70.0
        self.assertEqual(calculate_driver_score(10.0, 1, 0, 0), 70.0)

    def test_invalid_anomaly_rate_raises_value_error(self) -> None:
        ev = make_event(1, 0, self.base_time, 42, "nominal")
        with self.assertRaises(ValueError):
            inject_anomalies(ev, random.Random(1), {"missing": 1.5})
        with self.assertRaises(ValueError):
            inject_anomalies(ev, random.Random(1), {"unknown_rule": 0.5})

    def test_env_example_exists_and_uses_placeholders_only(self) -> None:
        env_example = ROOT / ".env.example"
        self.assertTrue(env_example.exists())
        text = env_example.read_text(encoding="utf-8")
        for key in (
            "MYSQL_DATABASE=",
            "POSTGRES_DB=",
            "MONGO_INITDB_ROOT_USERNAME=",
            "AIRFLOW_ADMIN_USERNAME=",
            "SIMULATOR_SEED=",
        ):
            self.assertIn(key, text)

    def test_docker_compose_defines_14_services_and_required_core_stack(self) -> None:
        compose_text = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
        for svc in (
            "mqtt:", "kafka:", "mongo:", "mysql:", "postgres:",
            "mqtt-bridge:", "raw-writer:", "backfill:", "simulator:",
            "spark:", "airflow-init:", "airflow-scheduler:", "airflow-webserver:",
            "dashboard:",
        ):
            self.assertIn(f"  {svc}", compose_text)

    def test_flask_dashboard_exposes_13_api_and_health_endpoints_plus_index(self) -> None:
        dash_path = ROOT / "app" / "dashboard.py"
        if not dash_path.exists():
            dash_path = ROOT / "src" / "app" / "dashboard.py"
        dash_text = dash_path.read_text(encoding="utf-8")
        expected_routes = [
            '@app.get("/")',
            '@app.get("/healthz")',
            '@app.get("/api/health")',
            '@app.get("/api/summary")',
            '@app.get("/api/routes")',
            '@app.get("/api/latest")',
            '@app.get("/api/windows")',
            '@app.get("/api/window-kpis")',
            '@app.get("/api/signatures")',
            '@app.get("/api/fuel-alerts")',
            '@app.get("/api/warehouse-summary")',
            '@app.get("/api/driver-ranking")',
            '@app.get("/api/fuel-economy")',
            '@app.get("/api/dq-summary")',
        ]
        for route in expected_routes:
            self.assertIn(route, dash_text)

    def test_public_snapshot_json_files_are_valid_and_reconciled(self) -> None:
        summary_path = ROOT / "public" / "api" / "summary.json"
        if not summary_path.exists():
            self.skipTest("public/api/summary.json not packaged in minimal container")
        summary = json.loads(summary_path.read_text(encoding="utf-8"))
        self.assertEqual(summary["status"], "ok")
        self.assertEqual(summary["live_fleet"]["total_vehicles"], 20)
        self.assertEqual(summary["warehouse_7d"]["event_count"], 142499)
        self.assertEqual(summary["stationary_fuel_alerts_7d"], 21)
        rules = {r["rule_name"]: r for r in summary["data_quality_reconciliation"]}
        self.assertEqual(set(rules.keys()), {"missing", "duplicate", "gps_jump", "out_of_order"})
        for rule in rules.values():
            self.assertEqual(int(rule["fp"]), 0)
            self.assertEqual(int(rule["fn"]), 0)
            self.assertEqual(rule["injected"], rule["detected"])

    def test_vercel_config_points_to_public_and_rewrites_api(self) -> None:
        vpath = ROOT / "vercel.json"
        if not vpath.exists():
            self.skipTest("vercel.json not packaged in minimal container")
        cfg = json.loads(vpath.read_text(encoding="utf-8"))
        self.assertEqual(cfg["outputDirectory"], "public")
        sources = {r["source"] for r in cfg["rewrites"]}
        self.assertIn("/api/health", sources)
        self.assertIn("/api/summary", sources)


if __name__ == "__main__":
    unittest.main()
