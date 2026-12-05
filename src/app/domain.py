from __future__ import annotations

from datetime import datetime, timedelta, timezone
import math
import random
from typing import Any
from uuid import NAMESPACE_URL, uuid5

from app.routes_data import (
    ATTRIBUTION,
    CITY_LANDMARKS,
    DRIVER_NAMES,
    LICENSE_PLATES,
    ROUTES,
    ROUTE_IDS,
    vehicle_route_id,
    vehicle_tank_capacity_l,
)

WIB = timezone(timedelta(hours=7))

# Default primary corridor kept as ROUTE for backward compatibility with unit tests
ROUTE: list[tuple[float, float]] = list(ROUTES["RTE-SBY-MLG"]["waypoints_latlon"])


def haversine_km(
    lat_a: float, lon_a: float, lat_b: float, lon_b: float
) -> float:
    lat1, lat2 = math.radians(lat_a), math.radians(lat_b)
    delta_lat = lat2 - lat1
    delta_lon = math.radians(lon_b - lon_a)
    value = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(delta_lon / 2) ** 2
    )
    return 6371.0 * 2.0 * math.asin(math.sqrt(min(1.0, max(0.0, value))))


def haversine_m(
    lat_a: float, lon_a: float, lat_b: float, lon_b: float
) -> float:
    return haversine_km(lat_a, lon_a, lat_b, lon_b) * 1000.0


_haversine_km = haversine_km

# Precompute cumulative segment lengths for each of the 4 East Java corridors
_PRECOMPUTED_ROUTES: dict[str, dict[str, Any]] = {}
for _rid, _rmeta in ROUTES.items():
    _pts = _rmeta["waypoints_latlon"]
    _segs = [
        haversine_km(*_pts[idx], *_pts[idx + 1])
        for idx in range(len(_pts) - 1)
    ]
    _cum = [0.0]
    for _seg_len in _segs:
        _cum.append(_cum[-1] + _seg_len)
    _PRECOMPUTED_ROUTES[_rid] = {
        "waypoints": _pts,
        "segments_km": _segs,
        "cumulative_km": _cum,
        "length_km": _cum[-1],
    }


def route_position(route_id: str, position: float) -> tuple[float, float]:
    rcfg = _PRECOMPUTED_ROUTES.get(route_id, _PRECOMPUTED_ROUTES["RTE-SBY-MLG"])
    waypoints = rcfg["waypoints"]
    segments = rcfg["segments_km"]
    cumulative = rcfg["cumulative_km"]
    total_km = rcfg["length_km"]
    distance_km = min(max(position, 0.0), 1.0) * total_km
    index = next(
        (
            idx
            for idx, segment_end in enumerate(cumulative[1:])
            if distance_km <= segment_end
        ),
        len(waypoints) - 2,
    )
    segment_start = cumulative[index]
    seg_len = segments[index] if segments[index] > 0 else 1e-9
    fraction = min(max((distance_km - segment_start) / seg_len, 0.0), 1.0)
    lat_a, lon_a = waypoints[index]
    lat_b, lon_b = waypoints[index + 1]
    return (
        lat_a + (lat_b - lat_a) * fraction,
        lon_a + (lon_b - lon_a) * fraction,
    )


def _route_position(position: float) -> tuple[float, float]:
    return route_position("RTE-SBY-MLG", position)


# Deterministic risk multiplier per vehicle (1..20) so 7-day analytics distinguishes
# exemplary drivers, average commercial drivers, and aggressive/high-risk drivers.
DRIVER_RISK_TIER: dict[int, str] = {
    1: "aggressive",
    2: "standard",
    3: "exemplary",
    4: "standard",
    5: "standard",
    6: "aggressive",
    7: "exemplary",
    8: "standard",
    9: "standard",
    10: "standard",
    11: "exemplary",
    12: "aggressive",
    13: "standard",
    14: "standard",
    15: "exemplary",
    16: "standard",
    17: "standard",
    18: "aggressive",
    19: "exemplary",
    20: "aggressive",
}

# Target moving fuel consumo rate in L/second (at ~55 km/h = ~0.01528 km/s):
# Exemplary drivers achieve ~3.9-4.2 km/L, standard ~3.3-3.6 km/L, aggressive ~2.6-2.9 km/L.
FUEL_BURN_L_PER_SEC: dict[str, float] = {
    "exemplary": 0.0038,
    "standard": 0.0045,
    "aggressive": 0.0056,
}


def make_event(
    vehicle_number: int,
    sequence_no: int,
    event_time: datetime,
    seed: int,
    scenario: str = "demo",
) -> dict[str, Any]:
    if not 1 <= vehicle_number <= 20:
        raise ValueError("vehicle_number must be between 1 and 20")
    if sequence_no < 0:
        raise ValueError("sequence_no must be non-negative")
    if event_time.tzinfo is None:
        raise ValueError("event_time must be timezone-aware")
    if scenario not in {"demo", "nominal"}:
        raise ValueError("scenario must be 'demo' or 'nominal'")

    vehicle_id = f"TRK-{vehicle_number:03d}"
    device_id = f"DEV-{vehicle_number:03d}"
    driver_id = f"DRV-{vehicle_number:03d}"
    route_id = vehicle_route_id(vehicle_number)
    rcfg = _PRECOMPUTED_ROUTES[route_id]
    route_length_km = rcfg["length_km"]
    tier = DRIVER_RISK_TIER.get(vehicle_number, "standard")
    rng = random.Random(seed + vehicle_number * 1_000_003 + sequence_no)

    day_second = sequence_no % 86_400
    day_index = sequence_no // 86_400
    is_demo_event = scenario == "demo" and day_second < 120
    has_demo_stop = scenario == "demo" and vehicle_number in {1, 6, 14}
    day_route_tick = day_second
    if has_demo_stop and day_second >= 70:
        day_route_tick = day_second - 30
    elif has_demo_stop and is_demo_event and day_second >= 40:
        day_route_tick = 40
    route_tick = day_index * (86_400 - (30 if has_demo_stop else 0)) + day_route_tick

    # Cruise speed and distance along the assigned East Java corridor
    base_cruise_kmh = 52.0 + (vehicle_number % 4) * 3.5
    travelled_km = (
        route_tick * base_cruise_kmh / 3600.0
        + (vehicle_number - 1) * route_length_km / 20.0
    ) % (2.0 * route_length_km)
    if travelled_km > route_length_km:
        travelled_km = 2.0 * route_length_km - travelled_km
    progress = travelled_km / route_length_km
    latitude, longitude = route_position(route_id, progress)

    speed = max(
        0.0,
        min(
            88.0,
            base_cruise_kmh
            + 12.0 * math.sin((sequence_no + vehicle_number * 7) / 25.0)
            + rng.uniform(-2.5, 2.5),
        ),
    )
    tank_capacity_l = vehicle_tank_capacity_l(vehicle_number)
    burn_rate = FUEL_BURN_L_PER_SEC[tier] * (1.0 + ((vehicle_number % 3) - 1) * 0.04)
    fuel_l = tank_capacity_l * 0.85 - day_second * burn_rate

    # In demo scenario, trucks 1, 6, 14 suffer a >10% stationary fuel drop between tick 40 and 69
    if has_demo_stop and 69 <= day_second < 86_400:
        demo_loss_l = (tank_capacity_l * 0.85 - 40 * burn_rate) * 0.12
        fuel_l -= demo_loss_l

    accel = rng.uniform(-0.9, 0.9)

    # Deterministic signature episodes in demo window (day_second < 120) and periodic daily pattern
    if is_demo_event:
        if vehicle_number == 1 or (tier == "aggressive" and vehicle_number % 2 == 0):
            if day_second == 20:
                accel = -3.6
            elif day_second == 21:
                accel = 3.1
            elif day_second == 22:
                speed = 90.1
        elif tier == "aggressive":
            if day_second == 25:
                accel = -3.8
            elif day_second == 26:
                speed = 92.4
        elif tier == "standard" and vehicle_number % 3 == 0:
            if day_second == 28:
                accel = -3.6
        if has_demo_stop and 40 <= day_second <= 69:
            speed = 0.0
            accel = 0.0
    elif scenario == "demo" and day_second >= 180 and day_second % 30 == 0:
        # Periodic signature events at 30-second aligned slots so both 1 Hz live
        # and 30s-stepped backfill capture distinct driver risk profiles
        block_slot = (day_second // 30) % 60
        half_hour_idx = day_second // 1800
        if tier == "aggressive":
            # Aggressive drivers (DRV-001, 006, 012, 018, 020) trigger frequent harsh events
            freq_gate = 1 if vehicle_number in {1, 20} else 2
            if half_hour_idx % freq_gate == 0:
                if block_slot in {6 + (vehicle_number % 5), 24 + (vehicle_number % 5)}:
                    accel = -3.7 - (vehicle_number % 4) * 0.25
                elif block_slot in {12 + (vehicle_number % 5), 36 + (vehicle_number % 5)}:
                    accel = 3.2 + (vehicle_number % 3) * 0.2
                elif block_slot in {18 + (vehicle_number % 5), 42 + (vehicle_number % 5)}:
                    speed = 91.5 + (vehicle_number % 5) * 1.1
        elif tier == "standard":
            # Standard drivers trigger occasional events scaled by vehicle_number
            mod_gate = 2 + (vehicle_number % 3)
            if half_hour_idx % mod_gate == 0:
                if block_slot == 8 + (vehicle_number % 10):
                    accel = -3.65
                elif block_slot == 22 + (vehicle_number % 10) and vehicle_number % 2 == 0:
                    speed = 90.8
                elif block_slot == 35 + (vehicle_number % 10) and vehicle_number % 4 == 0:
                    accel = 3.15
        elif tier == "exemplary":
            # Exemplary drivers (DRV-003, 007, 011, 015, 019): near-perfect scores (99.5 - 100.0)
            if vehicle_number == 15 and half_hour_idx == 7 and block_slot == 15:
                speed = 90.4
            elif vehicle_number == 19 and half_hour_idx == 11 and block_slot == 20:
                accel = -3.55

    fuel_l = max(5.0, min(tank_capacity_l, fuel_l))
    timestamp = event_time.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    local_date = event_time.astimezone(WIB).date()
    event_id = str(uuid5(NAMESPACE_URL, f"pid-4b:{device_id}:{sequence_no}:{timestamp}"))

    return {
        "schema_version": 1,
        "event_id": event_id,
        "device_id": device_id,
        "device_type": "telematics",
        "vehicle_id": vehicle_id,
        "driver_id": driver_id,
        "route_id": route_id,
        "trip_id": f"TRIP-{vehicle_number:03d}-{local_date.isoformat()}",
        "sequence_no": sequence_no,
        "timestamp": timestamp,
        "produced_at": timestamp,
        "data": {
            "lat": round(latitude, 6),
            "lon": round(longitude, 6),
            "speed_kmh": round(speed, 3),
            "fuel_l": round(fuel_l, 4),
            "fuel_pct": 100.0 * round(fuel_l, 4) / tank_capacity_l,
            "engine_temp_c": round(90.0 + rng.uniform(-2.0, 2.0), 2),
            "rpm": round(1500.0 + speed * 18.0, 1),
            "accel_ms2": round(accel, 3),
        },
    }


def inject_anomalies(
    event: dict[str, Any],
    rng: random.Random,
    rates: dict[str, float],
) -> tuple[dict[str, Any], list[str]]:
    injected = dict(event)
    injected["data"] = dict(event["data"])
    labels: list[str] = []

    for anomaly, rate in rates.items():
        if not 0.0 <= rate <= 1.0:
            raise ValueError(f"{anomaly} rate must be between 0 and 1")
        if rng.random() >= rate:
            continue
        if anomaly == "missing":
            injected["data"].pop("engine_temp_c", None)
        elif anomaly == "duplicate":
            labels.append(anomaly)
        elif anomaly == "gps_jump":
            injected["data"]["lat"] = min(89.0, injected["data"]["lat"] + 0.2)
        elif anomaly == "out_of_order":
            timestamp = datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00"))
            injected["timestamp"] = (
                timestamp.replace(microsecond=0) - timedelta(seconds=3)
            ).isoformat().replace("+00:00", "Z")
        else:
            raise ValueError(f"Unknown anomaly: {anomaly}")
        if anomaly != "duplicate":
            labels.append(anomaly)
    return injected, labels


def signature_types(
    speed_kmh: float | None, accel_ms2: float | None
) -> list[tuple[str, float, float]]:
    signatures: list[tuple[str, float, float]] = []
    if accel_ms2 is not None and accel_ms2 < -3.5:
        signatures.append(("harsh_braking", accel_ms2, -3.5))
    if accel_ms2 is not None and accel_ms2 > 3.0:
        signatures.append(("harsh_acceleration", accel_ms2, 3.0))
    if speed_kmh is not None and speed_kmh > 90.0:
        signatures.append(("overspeed", speed_kmh, 90.0))
    return signatures


def calculate_driver_score(
    distance_km: float,
    harsh_braking_count: int,
    harsh_acceleration_count: int,
    overspeed_count: int,
    min_qualifying_km: float = 10.0,
) -> float | None:
    """Compute daily or 7-day driver score (0..100) per spec.md Section 5.
    Returns None when distance_km <= 0 or distance_km < min_qualifying_km."""
    if distance_km <= 0 or distance_km < min_qualifying_km:
        return None
    penalty_points = (
        3 * int(harsh_braking_count)
        + 2 * int(harsh_acceleration_count)
        + 1 * int(overspeed_count)
    )
    raw_score = 100.0 - 100.0 * penalty_points / float(distance_km)
    return round(max(0.0, min(100.0, raw_score)), 2)


def evaluate_stopped_fuel_drop(
    start_fuel_l: float | None,
    end_fuel_l: float | None,
    duration_seconds: float,
    max_speed_kmh: float,
    displacement_m: float,
    max_gap_seconds: float,
    tank_capacity_l: float = 300.0,
    mode: str = "relatif_fuel_awal",
    threshold_fraction: float = 0.10,
) -> dict[str, Any]:
    """Evaluate stopped fuel-drop alert condition per spec.md Section 5 & A07.
    Supports both 'relatif_fuel_awal' (default) and 'relatif_kapasitas'."""
    if mode not in {"relatif_fuel_awal", "relatif_kapasitas"}:
        raise ValueError(f"Unsupported fuel drop mode: {mode}")
    if (
        start_fuel_l is None
        or end_fuel_l is None
        or not math.isfinite(start_fuel_l)
        or not math.isfinite(end_fuel_l)
        or start_fuel_l <= 0
        or end_fuel_l < 0
        or end_fuel_l >= start_fuel_l
        or duration_seconds <= 0
        or duration_seconds > 300
        or max_speed_kmh > 1.0
        or displacement_m > 30.0
        or max_gap_seconds > 10.0
    ):
        return {"triggered": False, "drop_l": 0.0, "drop_pct": 0.0, "mode": mode}

    drop_l = start_fuel_l - end_fuel_l
    denominator = start_fuel_l if mode == "relatif_fuel_awal" else tank_capacity_l
    if denominator <= 0:
        return {"triggered": False, "drop_l": drop_l, "drop_pct": 0.0, "mode": mode}
    fraction = drop_l / denominator
    return {
        "triggered": fraction > threshold_fraction,
        "drop_l": round(drop_l, 4),
        "drop_pct": round(fraction * 100.0, 2),
        "mode": mode,
        "denominator_l": denominator,
    }
