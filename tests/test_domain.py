import random
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

_SRC_DIR = Path(__file__).resolve().parent.parent / "src"
if _SRC_DIR.is_dir() and str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from app.domain import (
    ROUTES,
    calculate_driver_score,
    evaluate_stopped_fuel_drop,
    haversine_km,
    inject_anomalies,
    make_event,
    signature_types,
)


class EventContractTests(unittest.TestCase):
    def setUp(self):
        self.timestamp = datetime(2026, 11, 23, 0, 0, tzinfo=timezone.utc)

    def test_seed_and_event_time_make_sensor_values_repeatable(self):
        first = make_event(1, 10, self.timestamp, 42)
        second = make_event(1, 10, self.timestamp, 42)

        self.assertEqual(first, second)
        self.assertEqual(first["device_id"], "DEV-001")
        self.assertEqual(first["vehicle_id"], "TRK-001")
        self.assertEqual(first["route_id"], "RTE-SBY-MLG")
        self.assertAlmostEqual(
            first["data"]["fuel_pct"],
            100.0 * first["data"]["fuel_l"] / 320.0,
            places=5,
        )

    def test_event_requires_a_timezone_aware_timestamp(self):
        with self.assertRaises(ValueError):
            make_event(1, 0, datetime(2026, 11, 23), 42)

    def test_trip_id_uses_the_asia_jakarta_operational_date(self):
        event_time = datetime(2026, 11, 23, 17, 0, tzinfo=timezone.utc)

        event = make_event(1, 0, event_time, 42)

        self.assertEqual(event["trip_id"], "TRIP-001-2026-11-24")

    def test_injections_do_not_leak_ground_truth_into_payload(self):
        event = make_event(1, 10, self.timestamp, 42)
        changed, labels = inject_anomalies(
            event,
            random.Random(7),
            {"missing": 1, "duplicate": 1, "gps_jump": 1, "out_of_order": 1},
        )

        self.assertCountEqual(labels, ["missing", "duplicate", "gps_jump", "out_of_order"])
        self.assertNotIn("engine_temp_c", changed["data"])
        self.assertEqual(changed["event_id"], event["event_id"])
        self.assertNotIn("labels", changed)
        self.assertEqual(event["timestamp"], "2026-11-23T00:00:00Z")

    def test_signature_thresholds_are_strict(self):
        self.assertEqual(signature_types(90, -3.5), [])
        self.assertEqual(signature_types(90, 3.0), [])
        self.assertEqual(signature_types(90.1, -3.6), [
            ("harsh_braking", -3.6, -3.5),
            ("overspeed", 90.1, 90.0),
        ])
        self.assertEqual(signature_types(80, 3.1), [
            ("harsh_acceleration", 3.1, 3.0),
        ])

    def test_demo_scenario_contains_signature_and_stopped_fuel_drop(self):
        brake = make_event(1, 20, self.timestamp, 42)
        acceleration = make_event(1, 21, self.timestamp, 42)
        overspeed = make_event(1, 22, self.timestamp, 42)
        stop_start = make_event(1, 40, self.timestamp, 42)
        stop_end = make_event(1, 69, self.timestamp, 42)

        self.assertEqual(brake["data"]["accel_ms2"], -3.6)
        self.assertEqual(acceleration["data"]["accel_ms2"], 3.1)
        self.assertEqual(overspeed["data"]["speed_kmh"], 90.1)
        self.assertEqual(stop_start["data"]["speed_kmh"], 0)
        self.assertEqual(stop_end["data"]["speed_kmh"], 0)
        self.assertGreater(
            (stop_start["data"]["fuel_l"] - stop_end["data"]["fuel_l"])
            / stop_start["data"]["fuel_l"],
            0.10,
        )
        self.assertEqual(
            (stop_start["data"]["lat"], stop_start["data"]["lon"]),
            (stop_end["data"]["lat"], stop_end["data"]["lon"]),
        )

    def test_demo_is_one_shot_and_fuel_drop_persists_until_daily_refuel(self):
        before_drop = make_event(1, 40, self.timestamp, 42)["data"]["fuel_l"]
        at_drop = make_event(1, 69, self.timestamp, 42)["data"]["fuel_l"]
        after_drop = make_event(1, 120, self.timestamp, 42)["data"]["fuel_l"]
        end_of_day = make_event(1, 86_399, self.timestamp, 42)["data"]["fuel_l"]
        next_day = make_event(1, 86_400, self.timestamp, 42)["data"]["fuel_l"]
        later = make_event(1, 140, self.timestamp, 42)

        self.assertGreater(before_drop, at_drop)
        self.assertLess(after_drop, at_drop)
        self.assertLess(end_of_day, after_drop)
        self.assertGreater(next_day, end_of_day)
        self.assertEqual(signature_types(
            later["data"]["speed_kmh"], later["data"]["accel_ms2"]
        ), [])

    def test_simulated_positions_follow_east_java_corridors(self):
        self.assertEqual(len(ROUTES), 4)
        events = [
            make_event(vehicle_number, sequence_no, self.timestamp, 42, "nominal")
            for vehicle_number in range(1, 21)
            for sequence_no in (0, 1000, 5000)
        ]

        for event in events:
            latitude = event["data"]["lat"]
            longitude = event["data"]["lon"]
            self.assertTrue(-8.05 < latitude < -6.85)
            self.assertTrue(112.0 < longitude < 113.3)

    def test_driver_score_formula_and_distance_thresholds_a06(self):
        # D = 0 -> None
        self.assertIsNone(calculate_driver_score(0.0, 1, 1, 1))
        # D < 10 km -> None (excluded from primary ranking)
        self.assertIsNone(calculate_driver_score(9.99, 0, 0, 0))
        # D = 100 km with 2 braking (6), 1 accel (2), 3 overspeed (3) -> penalty = 11 -> score = 89.0
        self.assertEqual(calculate_driver_score(100.0, 2, 1, 3), 89.0)
        # Heavy penalties clamp cleanly at 0.0
        self.assertEqual(calculate_driver_score(20.0, 10, 5, 5), 0.0)

    def test_stopped_fuel_drop_modes_and_boundaries_a07(self):
        # Default mode: relatif_fuel_awal (start 200 L, tank 300 L)
        # Drop 21 L (10.5% of 200 L) while stopped 30s -> triggers
        res_21 = evaluate_stopped_fuel_drop(
            start_fuel_l=200.0,
            end_fuel_l=179.0,
            duration_seconds=30.0,
            max_speed_kmh=0.0,
            displacement_m=0.0,
            max_gap_seconds=1.0,
            tank_capacity_l=300.0,
            mode="relatif_fuel_awal",
        )
        self.assertTrue(res_21["triggered"])
        self.assertEqual(res_21["drop_pct"], 10.5)

        # Drop 20 L (exact 10.0% of 200 L) -> strict inequality > 10% does NOT trigger
        res_20 = evaluate_stopped_fuel_drop(
            start_fuel_l=200.0,
            end_fuel_l=180.0,
            duration_seconds=30.0,
            max_speed_kmh=0.0,
            displacement_m=0.0,
            max_gap_seconds=1.0,
            tank_capacity_l=300.0,
            mode="relatif_fuel_awal",
        )
        self.assertFalse(res_20["triggered"])

        # Capacity mode: relatif_kapasitas (tank 300 L)
        # Drop 31 L (10.33% of 300 L) -> triggers; Drop 30 L (10.0% of 300 L) -> does not trigger
        res_cap_31 = evaluate_stopped_fuel_drop(
            start_fuel_l=200.0,
            end_fuel_l=169.0,
            duration_seconds=30.0,
            max_speed_kmh=0.0,
            displacement_m=5.0,
            max_gap_seconds=5.0,
            tank_capacity_l=300.0,
            mode="relatif_kapasitas",
        )
        self.assertTrue(res_cap_31["triggered"])

        res_cap_30 = evaluate_stopped_fuel_drop(
            start_fuel_l=200.0,
            end_fuel_l=170.0,
            duration_seconds=30.0,
            max_speed_kmh=0.0,
            displacement_m=5.0,
            max_gap_seconds=5.0,
            tank_capacity_l=300.0,
            mode="relatif_kapasitas",
        )
        self.assertFalse(res_cap_30["triggered"])

        # Moving truck (speed > 1.0 km/h), refuel (end > start), or missing fuel -> no false alert
        self.assertFalse(
            evaluate_stopped_fuel_drop(200.0, 150.0, 60.0, 12.0, 0.0, 1.0)["triggered"]
        )
        self.assertFalse(
            evaluate_stopped_fuel_drop(150.0, 220.0, 60.0, 0.0, 0.0, 1.0)["triggered"]
        )
        self.assertFalse(
            evaluate_stopped_fuel_drop(None, 150.0, 60.0, 0.0, 0.0, 1.0)["triggered"]
        )


if __name__ == "__main__":
    unittest.main()
