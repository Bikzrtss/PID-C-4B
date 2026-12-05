from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
import json
import math
import os
from pathlib import Path
import time
from typing import Any, Iterator
from uuid import NAMESPACE_URL, uuid5

import pandas as pd
import pendulum
import psycopg2
from psycopg2.extras import execute_values
import pymysql
from pymongo import MongoClient

try:
    from airflow import DAG
    from airflow.operators.python import PythonOperator
    HAS_AIRFLOW = True
except ImportError:
    HAS_AIRFLOW = False

from app.domain import signature_types

DQ_RULES = ("missing", "duplicate", "gps_jump", "out_of_order")
CHUNK_SIZE = 5000
WIB = timezone(timedelta(hours=7))


def _env(name: str, default: str | None = None) -> str:
    value = os.getenv(name, default)
    if value is None:
        raise RuntimeError(f"Required environment variable {name} is not set")
    return value


def _haversine_m(lat_a: float, lon_a: float, lat_b: float, lon_b: float) -> float:
    from math import asin, cos, radians, sin, sqrt

    lat1, lat2 = radians(lat_a), radians(lat_b)
    dlat = lat2 - lat1
    dlon = radians(lon_b - lon_a)
    value = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 6_371_000 * 2 * asin(sqrt(min(1.0, max(0.0, value))))


def _chunks(cursor: Iterator[dict], size: int) -> Iterator[list[dict]]:
    chunk: list[dict] = []
    for item in cursor:
        chunk.append(item)
        if len(chunk) == size:
            yield chunk
            chunk = []
    if chunk:
        yield chunk


def _load_ledger() -> tuple[dict[str, set[str]], bool]:
    path = Path(os.getenv("INJECTION_LEDGER", "/data/injection-ledger.jsonl"))
    if not path.exists():
        return {}, False
    ledger: dict[str, set[str]] = {}
    with path.open(encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
                event_id = str(entry["event_id"])
                labels = set(entry["labels"])
            except (json.JSONDecodeError, KeyError, TypeError) as error:
                raise ValueError(f"Invalid injection ledger at line {line_number}: {error}") from error
            ledger.setdefault(event_id, set()).update(labels)
    return ledger, True


def _process_chunk(
    documents: list[dict],
    master: pd.DataFrame,
    connection: Any,
    run_id: str,
    previous_events: dict[str, tuple[pd.Timestamp, float, float, float | None]],
    stop_states: dict[str, dict[str, Any]],
    ledger: dict[str, set[str]],
    seen_event_ids: set[str],
    injected_seen: dict[str, set[str]],
    detected_seen: dict[str, set[str]],
    false_positive_seen: dict[str, set[str]],
) -> tuple[int, int, int]:
    records: list[dict[str, Any]] = []
    for document in documents:
        payload = document.get("payload")
        if isinstance(payload, dict):
            source = document.get("source", {})
            records.append({
                **payload,
                "source_partition": source.get("partition", -1),
                "source_offset": source.get("offset", -1),
            })
    if not records:
        return 0, len(documents), 0

    frame = pd.json_normalize(records, sep="_")
    for field in (
        "event_id", "vehicle_id", "device_id", "driver_id", "route_id",
        "trip_id", "timestamp", "data_lat", "data_lon", "data_speed_kmh",
        "data_fuel_l", "data_engine_temp_c", "data_accel_ms2",
    ):
        if field not in frame.columns:
            frame[field] = None
    frame["event_id"] = frame["event_id"].astype("string")
    frame["event_time"] = pd.to_datetime(frame["timestamp"], utc=True, errors="coerce")
    for event_id in set(frame["event_id"].dropna().astype(str)):
        for rule in ledger.get(event_id, set()).intersection(DQ_RULES):
            injected_seen[rule].add(event_id)
    for target, source in (
        ("latitude", "data_lat"),
        ("longitude", "data_lon"),
        ("speed_kmh", "data_speed_kmh"),
        ("fuel_l", "data_fuel_l"),
        ("engine_temp_c", "data_engine_temp_c"),
        ("accel_ms2", "data_accel_ms2"),
    ):
        frame[target] = pd.to_numeric(frame[source], errors="coerce")

    valid_id = frame["event_id"].notna()
    duplicate_mask = valid_id & (
        frame.duplicated("event_id", keep="first")
        | frame["event_id"].isin(seen_event_ids)
    )
    duplicate_ids = set(frame.loc[duplicate_mask, "event_id"].dropna().astype(str))
    for event_id in duplicate_ids:
        detected_seen["duplicate"].add(event_id)
    seen_event_ids.update(
        frame.loc[valid_id & ~duplicate_mask, "event_id"].dropna().astype(str)
    )
    frame = frame.loc[~duplicate_mask].copy()

    missing_mask = frame["data_engine_temp_c"].isna() | frame["data_fuel_l"].isna()
    missing_ids = set(frame.loc[missing_mask, "event_id"].dropna().astype(str))
    for event_id in missing_ids:
        detected_seen["missing"].add(event_id)

    out_of_order_ids: set[str] = set()
    gps_jump_ids: set[str] = set()
    event_distances: dict[str, float] = {}
    event_fuel_consumption: dict[str, float] = {}
    batch_fuel_alerts: list[tuple[Any, ...]] = []

    ordered = frame.sort_values(["source_partition", "source_offset"])
    for row in ordered.itertuples(index=False):
        if (
            pd.isna(row.event_id)
            or pd.isna(row.vehicle_id)
            or pd.isna(row.event_time)
            or pd.isna(row.latitude)
            or pd.isna(row.longitude)
            or pd.isna(row.speed_kmh)
            or not 0 <= row.speed_kmh <= 160
            or (not pd.isna(row.fuel_l) and row.fuel_l < 0)
            or (not pd.isna(row.fuel_l) and row.fuel_l > 400)
            or not -90 <= row.latitude <= 90
            or not -180 <= row.longitude <= 180
        ):
            continue
        event_id = str(row.event_id)
        vid = str(row.vehicle_id)
        previous = previous_events.get(vid)
        if previous is not None:
            previous_time, previous_lat, previous_lon, previous_fuel = previous
            elapsed = (row.event_time - previous_time).total_seconds()
            distance_m = _haversine_m(
                previous_lat, previous_lon, float(row.latitude), float(row.longitude)
            )
            is_ooo = elapsed < 0
            # When elapsed <= 0 (out-of-order), only flag gps_jump if coordinate jumped > 5 km (e.g. +0.2 deg = 22.2 km)
            # When elapsed > 0, flag gps_jump if implied speed exceeds 160 km/h
            is_jump = (distance_m > 5000.0) if elapsed <= 0 else ((distance_m / elapsed * 3.6) > 160.0)
            if is_ooo:
                out_of_order_ids.add(event_id)
            if is_jump:
                gps_jump_ids.add(event_id)
            if is_ooo or is_jump:
                continue
            if elapsed > 0:
                if elapsed <= 120:
                    event_distances[event_id] = distance_m / 1000.0
                    # Only count fuel drop as moving consumption when vehicle actually moved (>1 km/h)
                    # and drop within a single step is physically plausible (< 2.0 L)
                    if (
                        distance_m > 0.5
                        and float(row.speed_kmh) > 1.0
                        and previous_fuel is not None
                        and not pd.isna(row.fuel_l)
                        and 0.0 <= (previous_fuel - float(row.fuel_l)) <= 2.0
                    ):
                        event_fuel_consumption[event_id] = previous_fuel - float(row.fuel_l)
                else:
                    event_distances[event_id] = 0.0
        else:
            # First observed sample for this vehicle: check if lat jumped off East Java corridor (> -6.0)
            if float(row.latitude) > -6.8:
                gps_jump_ids.add(event_id)
                continue
            event_distances[event_id] = 0.0
        event_fuel_consumption.setdefault(event_id, 0.0)

        # Evaluate stopped fuel-drop alert condition across valid ordered samples
        if not pd.isna(row.fuel_l) and math.isfinite(float(row.fuel_l)):
            cur_fuel = float(row.fuel_l)
            cur_speed = float(row.speed_kmh)
            cur_lat = float(row.latitude)
            cur_lon = float(row.longitude)
            st = stop_states.get(vid)
            if st is None:
                stop_states[vid] = {
                    "last_time": row.event_time,
                    "last_fuel": cur_fuel,
                    "stop_start_time": row.event_time if cur_speed <= 1.0 else None,
                    "stop_start_event_id": event_id if cur_speed <= 1.0 else None,
                    "stop_start_fuel": cur_fuel if cur_speed <= 1.0 else None,
                    "stop_start_lat": cur_lat,
                    "stop_start_lon": cur_lon,
                    "alert_emitted": False,
                }
            else:
                gap_sec = (row.event_time - st["last_time"]).total_seconds()
                if cur_speed > 1.0 or gap_sec > 10.0 or cur_fuel > st["last_fuel"]:
                    st["stop_start_time"] = row.event_time if cur_speed <= 1.0 else None
                    st["stop_start_event_id"] = event_id if cur_speed <= 1.0 else None
                    st["stop_start_fuel"] = cur_fuel if cur_speed <= 1.0 else None
                    st["stop_start_lat"] = cur_lat
                    st["stop_start_lon"] = cur_lon
                    st["alert_emitted"] = False
                else:
                    if st["stop_start_time"] is None:
                        st["stop_start_time"] = row.event_time
                        st["stop_start_event_id"] = event_id
                        st["stop_start_fuel"] = cur_fuel
                        st["stop_start_lat"] = cur_lat
                        st["stop_start_lon"] = cur_lon
                        st["alert_emitted"] = False
                    else:
                        disp_m = _haversine_m(
                            st["stop_start_lat"], st["stop_start_lon"], cur_lat, cur_lon
                        )
                        dur_sec = (row.event_time - st["stop_start_time"]).total_seconds()
                        if disp_m > 30.0 or dur_sec > 300.0:
                            st["stop_start_time"] = row.event_time
                            st["stop_start_event_id"] = event_id
                            st["stop_start_fuel"] = cur_fuel
                            st["stop_start_lat"] = cur_lat
                            st["stop_start_lon"] = cur_lon
                            st["alert_emitted"] = False
                            dur_sec = 0.0
                        start_f = st["stop_start_fuel"]
                        if (
                            not st["alert_emitted"]
                            and 0 < dur_sec <= 300.0
                            and start_f is not None
                            and start_f > 0
                            and (start_f - cur_fuel) / start_f > 0.10
                        ):
                            aid = str(uuid5(NAMESPACE_URL, f"pid4b:fuel:{vid}:{st['stop_start_event_id']}"))
                            drop_pct = 100.0 * (start_f - cur_fuel) / start_f
                            batch_fuel_alerts.append((
                                aid,
                                vid,
                                row.event_time.to_pydatetime(),
                                st["stop_start_event_id"],
                                float(start_f),
                                float(cur_fuel),
                                float(drop_pct),
                                cur_lat,
                                cur_lon,
                                "stopped fuel decrease >10% (relatif_fuel_awal) within 5 minutes",
                            ))
                            st["alert_emitted"] = True
                st["last_time"] = row.event_time
                st["last_fuel"] = cur_fuel

        previous_events[vid] = (
            row.event_time,
            float(row.latitude),
            float(row.longitude),
            None if pd.isna(row.fuel_l) else float(row.fuel_l),
        )

    for event_id in out_of_order_ids:
        detected_seen["out_of_order"].add(event_id)
    for event_id in gps_jump_ids:
        detected_seen["gps_jump"].add(event_id)

    invalid_mask = (
        frame["event_id"].isna()
        | frame["vehicle_id"].isna()
        | frame["device_id"].isna()
        | frame["event_time"].isna()
        | frame["latitude"].isna()
        | frame["longitude"].isna()
        | ~frame["latitude"].between(-90, 90)
        | ~frame["longitude"].between(-180, 180)
    )
    quarantined_count = int(invalid_mask.sum())
    frame = frame.loc[
        ~invalid_mask
        & ~frame["event_id"].isin(gps_jump_ids)
        & ~frame["event_id"].isin(out_of_order_ids)
    ].copy()
    quarantined_count += len(gps_jump_ids) + len(out_of_order_ids)
    frame["distance_km"] = frame["event_id"].map(event_distances).fillna(0.0)
    frame["fuel_consumed_l"] = frame["event_id"].map(event_fuel_consumption).fillna(0.0)
    frame = frame.merge(master, on=["vehicle_id", "device_id"], how="left", validate="many_to_one")
    frame["driver_id"] = frame["driver_id"].fillna(frame["assigned_driver_id"])
    frame["route_id"] = frame["route_id"].fillna(frame["master_route_id"])
    unknown_master = (
        frame["tank_capacity_l"].isna()
        | frame["assigned_driver_id"].isna()
        | frame["display_name"].isna()
        | (frame["driver_id"] != frame["assigned_driver_id"])
    )
    quarantined_count += int(unknown_master.sum())
    frame = frame.loc[~unknown_master].copy()
    domain_invalid = (
        ~frame["speed_kmh"].between(0, 160)
        | (frame["fuel_l"] < 0)
        | (frame["fuel_l"] > frame["tank_capacity_l"])
    )
    quarantined_count += int(domain_invalid.sum())
    frame = frame.loc[~domain_invalid].copy()

    detected_by_rule = {
        "missing": missing_ids,
        "duplicate": duplicate_ids,
        "gps_jump": gps_jump_ids,
        "out_of_order": out_of_order_ids,
    }
    audit_rows = []
    for rule, event_ids in detected_by_rule.items():
        for event_id in event_ids:
            action = "quarantined" if rule in {"gps_jump", "out_of_order"} else (
                "duplicate_excluded" if rule == "duplicate" else "flagged"
            )
            reason = {
                "missing": "required sensor value is missing",
                "duplicate": "event_id was already seen in this batch",
                "gps_jump": "implied GPS speed exceeded 160 km/h",
                "out_of_order": "event time moved backward in Kafka partition order",
            }[rule]
            audit_rows.append((run_id, event_id, rule, action, reason))
            if event_id not in ledger or rule not in ledger[event_id]:
                false_positive_seen[rule].add(event_id)
    for rule, event_ids in detected_by_rule.items():
        detected_seen[rule].update(event_ids)

    frame["local_date"] = frame["event_time"].dt.tz_convert("Asia/Jakarta").dt.date
    frame["date_key"] = frame["local_date"].map(lambda value: int(value.strftime("%Y%m%d")))
    if not frame.empty:
        fallback_trip = (
            "TRIP-"
            + frame["vehicle_id"].astype(str).str.split("-").str[-1]
            + "-"
            + frame["local_date"].astype(str)
        )
        frame["trip_id"] = frame["trip_id"].fillna(fallback_trip)
        frame["grid_code"] = (
            frame["latitude"].map(lambda v: f"{float(v):.4f}")
            + ":"
            + frame["longitude"].map(lambda v: f"{float(v):.4f}")
        )
    else:
        frame["trip_id"] = pd.Series(dtype="string")
        frame["grid_code"] = pd.Series(dtype="string")
    frame["dq_status"] = frame["event_id"].map(
        lambda event_id: "missing_sensor" if str(event_id) in missing_ids else "accepted"
    )

    accepted_count = len(frame)
    with connection, connection.cursor() as cursor:
        date_rows = [
            (
                int(row.date_key),
                row.local_date,
                row.local_date.year,
                row.local_date.month,
                row.local_date.day,
                row.local_date.isoweekday(),
                row.local_date.isoweekday() >= 6,
            )
            for row in frame[["date_key", "local_date"]].drop_duplicates().itertuples(index=False)
        ]
        if date_rows:
            execute_values(
                cursor,
                """
                INSERT INTO dim_date (date_key, local_date, year, month, day, day_of_week, is_weekend)
                VALUES %s
                ON CONFLICT (date_key) DO UPDATE SET
                    day_of_week = EXCLUDED.day_of_week,
                    is_weekend = EXCLUDED.is_weekend
                """,
                date_rows,
            )
        location_rows = [
            (row.grid_code, float(row.latitude), float(row.longitude))
            for row in frame[["grid_code", "latitude", "longitude"]].drop_duplicates().itertuples(index=False)
        ]
        if location_rows:
            execute_values(
                cursor,
                """
                INSERT INTO dim_location (grid_code, latitude, longitude) VALUES %s
                ON CONFLICT (grid_code) DO NOTHING
                """,
                location_rows,
            )
        if batch_fuel_alerts:
            execute_values(
                cursor,
                """
                INSERT INTO realtime_fuel_alerts
                    (alert_id, vehicle_id, detected_at, start_event_id,
                     start_fuel_l, end_fuel_l, drop_pct, latitude, longitude, rule)
                VALUES %s
                ON CONFLICT (alert_id) DO NOTHING
                """,
                batch_fuel_alerts,
            )
        if accepted_count:
            cursor.execute("SELECT vehicle_key, vehicle_id FROM dim_vehicle")
            vehicle_keys = {vehicle_id: key for key, vehicle_id in cursor.fetchall()}
            cursor.execute("SELECT driver_key, driver_id FROM dim_driver")
            driver_keys = {driver_id: key for key, driver_id in cursor.fetchall()}
            cursor.execute("SELECT route_key, route_id FROM dim_route")
            route_keys = {route_id: key for key, route_id in cursor.fetchall()}
            grid_codes = frame["grid_code"].drop_duplicates().tolist()
            cursor.execute(
                "SELECT location_key, grid_code FROM dim_location WHERE grid_code = ANY(%s)",
                (grid_codes,),
            )
            location_keys = {grid: key for key, grid in cursor.fetchall()}
            fact_rows = []
            driving_event_rows = []
            penalty_by_signature = {
                "harsh_braking": 3,
                "harsh_acceleration": 2,
                "overspeed": 1,
            }
            for row in frame.itertuples(index=False):
                r_key = route_keys.get(str(row.route_id))
                fact_rows.append((
                    str(row.event_id),
                    vehicle_keys[row.vehicle_id],
                    driver_keys[row.driver_id],
                    r_key,
                    int(row.date_key),
                    location_keys[row.grid_code],
                    str(row.trip_id),
                    row.event_time.to_pydatetime(),
                    float(row.latitude),
                    float(row.longitude),
                    None if pd.isna(row.speed_kmh) else float(row.speed_kmh),
                    None if pd.isna(row.fuel_l) else float(row.fuel_l),
                    None if pd.isna(row.engine_temp_c) else float(row.engine_temp_c),
                    None if pd.isna(row.accel_ms2) else float(row.accel_ms2),
                    float(row.distance_km),
                    float(row.fuel_consumed_l),
                    row.dq_status,
                    run_id,
                ))
                speed = None if pd.isna(row.speed_kmh) else float(row.speed_kmh)
                acceleration = None if pd.isna(row.accel_ms2) else float(row.accel_ms2)
                for signature_type, measured, threshold in signature_types(
                    speed, acceleration
                ):
                    driving_event_rows.append((
                        str(row.event_id),
                        signature_type,
                        vehicle_keys[row.vehicle_id],
                        driver_keys[row.driver_id],
                        r_key,
                        int(row.date_key),
                        row.event_time.to_pydatetime(),
                        measured,
                        threshold,
                        penalty_by_signature[signature_type],
                        run_id,
                    ))
            execute_values(
                cursor,
                """
                INSERT INTO fact_telematics
                    (event_id, vehicle_key, driver_key, route_key, date_key, location_key,
                     trip_id, event_time, latitude, longitude, speed_kmh, fuel_l,
                     engine_temp_c, accel_ms2, distance_km, fuel_consumed_l,
                     dq_status, load_run_id)
                VALUES %s
                ON CONFLICT (event_id) DO UPDATE SET
                    vehicle_key=EXCLUDED.vehicle_key,
                    driver_key=EXCLUDED.driver_key,
                    route_key=EXCLUDED.route_key,
                    date_key=EXCLUDED.date_key,
                    location_key=EXCLUDED.location_key,
                    trip_id=EXCLUDED.trip_id,
                    event_time=EXCLUDED.event_time,
                    latitude=EXCLUDED.latitude, longitude=EXCLUDED.longitude,
                    speed_kmh=EXCLUDED.speed_kmh, fuel_l=EXCLUDED.fuel_l,
                    engine_temp_c=EXCLUDED.engine_temp_c, accel_ms2=EXCLUDED.accel_ms2,
                    distance_km=EXCLUDED.distance_km,
                    fuel_consumed_l=EXCLUDED.fuel_consumed_l,
                    dq_status=EXCLUDED.dq_status, load_run_id=EXCLUDED.load_run_id
                """,
                fact_rows,
                page_size=1000,
            )
            if driving_event_rows:
                execute_values(
                    cursor,
                    """
                    INSERT INTO fact_driving_events
                        (event_id, signature_type, vehicle_key, driver_key, route_key, date_key,
                         event_time, measured_value, threshold_value, penalty_points,
                         load_run_id)
                    VALUES %s
                    ON CONFLICT (event_id, signature_type) DO UPDATE SET
                        vehicle_key=EXCLUDED.vehicle_key,
                        driver_key=EXCLUDED.driver_key,
                        route_key=EXCLUDED.route_key,
                        date_key=EXCLUDED.date_key,
                        event_time=EXCLUDED.event_time,
                        measured_value=EXCLUDED.measured_value,
                        threshold_value=EXCLUDED.threshold_value,
                        penalty_points=EXCLUDED.penalty_points,
                        load_run_id=EXCLUDED.load_run_id
                    """,
                    driving_event_rows,
                    page_size=1000,
                )
        if audit_rows:
            execute_values(
                cursor,
                """
                INSERT INTO dq_audit (run_id, event_id, rule_name, action, reason)
                VALUES %s ON CONFLICT (run_id, event_id, rule_name) DO NOTHING
                """,
                audit_rows,
                page_size=1000,
            )
    return accepted_count, quarantined_count, int(duplicate_mask.sum())


def load_fleet_day(**context: Any) -> dict[str, Any]:
    local_start = pendulum.instance(context["data_interval_start"]).in_timezone("Asia/Jakarta").start_of("day")
    local_end = local_start.add(days=1)
    utc_start = local_start.in_timezone("UTC")
    utc_end = local_end.in_timezone("UTC")
    start_text, end_text = utc_start.to_iso8601_string(), utc_end.to_iso8601_string()
    run_id = str(context["run_id"])
    ledger, ledger_available = _load_ledger()
    if not ledger_available:
        print("Injection ledger is not present; injected-vs-detected DQ metrics will be unavailable.")

    mongo = MongoClient(
        _env("MONGO_URI"),
        serverSelectionTimeoutMS=30000,
        connectTimeoutMS=60000,
        socketTimeoutMS=120000,
    )
    try:
        collection = mongo[_env("MONGO_DATABASE", "fleet")]["raw_events"]
        mongo_cursor = collection.find(
            {"payload.timestamp": {"$gte": start_text, "$lt": end_text}},
            {"payload": 1, "source.partition": 1, "source.offset": 1, "_id": 0},
        ).sort([("source.partition", 1), ("source.offset", 1)]).batch_size(CHUNK_SIZE)

        mysql = None
        for attempt in range(1, 7):
            try:
                mysql = pymysql.connect(
                    host=_env("MYSQL_HOST", "mysql"),
                    port=int(_env("MYSQL_PORT", "3306")),
                    user=_env("MYSQL_USER"),
                    password=_env("MYSQL_PASSWORD"),
                    database=_env("MYSQL_DATABASE", "fleet"),
                    cursorclass=pymysql.cursors.DictCursor,
                    connect_timeout=10,
                )
                break
            except pymysql.err.OperationalError:
                if attempt >= 6:
                    raise
                time.sleep(2 * attempt)
        try:
            with mysql.cursor() as mysql_cursor:
                mysql_cursor.execute(
                    """
                    SELECT v.vehicle_id, v.device_id,
                           COALESCE(v.license_plate, v.vehicle_id) AS license_plate,
                           COALESCE(v.route_id, 'RTE-SBY-MLG') AS master_route_id,
                           v.tank_capacity_l,
                           a.driver_id AS assigned_driver_id, d.display_name
                    FROM vehicles v
                    LEFT JOIN driver_assignments a
                        ON a.vehicle_id = v.vehicle_id AND a.valid_to IS NULL
                    LEFT JOIN drivers d ON d.driver_id = a.driver_id
                    """
                )
                master = pd.DataFrame(mysql_cursor.fetchall())
                mysql_cursor.execute(
                    """
                    SELECT route_id, route_name,
                           COALESCE(origin_city, 'Surabaya') AS origin_city,
                           COALESCE(destination_city, 'Malang') AS destination_city,
                           COALESCE(distance_km, 88.1) AS distance_km
                    FROM routes
                    """
                )
                routes_df = pd.DataFrame(mysql_cursor.fetchall())
        finally:
            mysql.close()

        if master.empty:
            raise RuntimeError("MySQL master table vehicles is empty")
        connection = psycopg2.connect(
            host=_env("POSTGRES_HOST", "postgres"),
            port=int(_env("POSTGRES_PORT", "5432")),
            dbname=_env("POSTGRES_DB", "fleet_warehouse"),
            user=_env("POSTGRES_USER"),
            password=_env("POSTGRES_PASSWORD"),
            connect_timeout=5,
        )
        try:
            with connection, connection.cursor() as cursor:
                vehicle_rows = [
                    (
                        row.vehicle_id,
                        row.device_id,
                        str(row.license_plate),
                        str(row.master_route_id),
                        float(row.tank_capacity_l),
                    )
                    for row in master.itertuples(index=False)
                ]
                execute_values(
                    cursor,
                    """
                    INSERT INTO dim_vehicle (vehicle_id, device_id, license_plate, route_id, tank_capacity_l)
                    VALUES %s
                    ON CONFLICT (vehicle_id) DO UPDATE SET
                        device_id=EXCLUDED.device_id,
                        license_plate=EXCLUDED.license_plate,
                        route_id=EXCLUDED.route_id,
                        tank_capacity_l=EXCLUDED.tank_capacity_l
                    """,
                    vehicle_rows,
                )
                driver_rows = [
                    (row.assigned_driver_id, row.display_name)
                    for row in master[
                        ["assigned_driver_id", "display_name"]
                    ].dropna().drop_duplicates().itertuples(index=False)
                ]
                if driver_rows:
                    execute_values(
                        cursor,
                        """
                        INSERT INTO dim_driver (driver_id, display_name) VALUES %s
                        ON CONFLICT (driver_id) DO UPDATE SET
                            display_name=EXCLUDED.display_name
                        """,
                        driver_rows,
                    )
                if not routes_df.empty:
                    route_rows = [
                        (
                            row.route_id,
                            row.route_name,
                            row.origin_city,
                            row.destination_city,
                            float(row.distance_km),
                        )
                        for row in routes_df.itertuples(index=False)
                    ]
                    execute_values(
                        cursor,
                        """
                        INSERT INTO dim_route (route_id, route_name, origin_city, destination_city, distance_km)
                        VALUES %s
                        ON CONFLICT (route_id) DO UPDATE SET
                            route_name=EXCLUDED.route_name,
                            origin_city=EXCLUDED.origin_city,
                            destination_city=EXCLUDED.destination_city,
                            distance_km=EXCLUDED.distance_km
                        """,
                        route_rows,
                    )
                cursor.execute(
                    """
                    INSERT INTO dq_runs
                        (run_id, interval_start, interval_end, extracted_count,
                         accepted_count, quarantined_count, duplicate_count)
                    VALUES (%s, %s, %s, 0, 0, 0, 0)
                    ON CONFLICT (run_id) DO UPDATE SET
                        extracted_count=0, accepted_count=0, quarantined_count=0,
                        duplicate_count=0, completed_at=now()
                    """,
                    (run_id, utc_start, utc_end),
                )
                cursor.execute("DELETE FROM dq_audit WHERE run_id = %s", (run_id,))
                cursor.execute("DELETE FROM dq_rule_metrics WHERE run_id = %s", (run_id,))

            previous_events: dict[
                str, tuple[pd.Timestamp, float, float, float | None]
            ] = {}
            stop_states: dict[str, dict[str, Any]] = {}
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT DISTINCT ON (v.vehicle_id)
                           v.vehicle_id, f.event_time, f.latitude, f.longitude, f.fuel_l
                    FROM fact_telematics f
                    JOIN dim_vehicle v USING (vehicle_key)
                    WHERE f.event_time >= %s - INTERVAL '120 seconds'
                      AND f.event_time < %s
                    ORDER BY v.vehicle_id, f.event_time DESC
                    """,
                    (utc_start, utc_start),
                )
                previous_events = {
                    vehicle_id: (
                        pd.Timestamp(event_time),
                        float(latitude),
                        float(longitude),
                        None if fuel_l is None else float(fuel_l),
                    )
                    for vehicle_id, event_time, latitude, longitude, fuel_l
                    in cursor.fetchall()
                }
            seen_event_ids: set[str] = set()
            injected_seen: dict[str, set[str]] = {rule: set() for rule in DQ_RULES}
            detected_seen: dict[str, set[str]] = {rule: set() for rule in DQ_RULES}
            false_positive_seen: dict[str, set[str]] = {rule: set() for rule in DQ_RULES}
            extracted_count = accepted_count = quarantined_count = duplicate_count = 0
            for documents in _chunks(mongo_cursor, CHUNK_SIZE):
                extracted_count += len(documents)
                accepted, quarantined, duplicates = _process_chunk(
                    documents, master, connection, run_id, previous_events, stop_states, ledger,
                    seen_event_ids, injected_seen, detected_seen, false_positive_seen,
                )
                accepted_count += accepted
                quarantined_count += quarantined
                duplicate_count += duplicates

            # Populate fact_fuel_alerts, fact_trip, and fact_driver_daily idempotently
            with connection, connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT v.vehicle_id, v.vehicle_key, r.route_key, dr.driver_key,
                           a.alert_id, a.detected_at,
                           (a.detected_at AT TIME ZONE 'Asia/Jakarta')::date AS local_date,
                           a.start_event_id, a.start_fuel_l, a.end_fuel_l,
                           a.drop_pct, a.latitude, a.longitude, a.rule
                    FROM realtime_fuel_alerts a
                    JOIN dim_vehicle v ON v.vehicle_id = a.vehicle_id
                    LEFT JOIN dim_route r ON r.route_id = v.route_id
                    LEFT JOIN dim_driver dr ON dr.driver_id = REPLACE(v.vehicle_id, 'TRK-', 'DRV-')
                    WHERE a.detected_at >= %s AND a.detected_at < %s
                    """,
                    (utc_start, utc_end),
                )
                alert_rows = cursor.fetchall()
                if alert_rows:
                    date_values = {
                        local_date: (
                            int(local_date.strftime("%Y%m%d")),
                            local_date,
                            local_date.year,
                            local_date.month,
                            local_date.day,
                            local_date.isoweekday(),
                            local_date.isoweekday() >= 6,
                        )
                        for *_, local_date, _, _, _, _, _, _, _ in alert_rows
                    }
                    execute_values(
                        cursor,
                        """
                        INSERT INTO dim_date (date_key, local_date, year, month, day, day_of_week, is_weekend)
                        VALUES %s ON CONFLICT (date_key) DO NOTHING
                        """,
                        list(date_values.values()),
                    )
                    execute_values(
                        cursor,
                        """
                        INSERT INTO fact_fuel_alerts
                            (alert_id, vehicle_key, driver_key, route_key, date_key,
                             detected_at, start_event_id, start_fuel_l, end_fuel_l,
                             drop_pct, latitude, longitude, rule, load_run_id)
                        VALUES %s
                        ON CONFLICT (alert_id) DO UPDATE SET
                            vehicle_key=EXCLUDED.vehicle_key,
                            driver_key=EXCLUDED.driver_key,
                            route_key=EXCLUDED.route_key,
                            date_key=EXCLUDED.date_key,
                            detected_at=EXCLUDED.detected_at,
                            start_event_id=EXCLUDED.start_event_id,
                            start_fuel_l=EXCLUDED.start_fuel_l,
                            end_fuel_l=EXCLUDED.end_fuel_l, drop_pct=EXCLUDED.drop_pct,
                            latitude=EXCLUDED.latitude, longitude=EXCLUDED.longitude,
                            rule=EXCLUDED.rule, load_run_id=EXCLUDED.load_run_id
                        """,
                        [
                            (
                                alert_id,
                                vehicle_key,
                                driver_key,
                                route_key,
                                int(local_date.strftime("%Y%m%d")),
                                detected_at,
                                start_event_id,
                                start_fuel_l,
                                end_fuel_l,
                                drop_pct,
                                latitude,
                                longitude,
                                rule,
                                run_id,
                            )
                            for (
                                _vid, vehicle_key, route_key, driver_key,
                                alert_id, detected_at, local_date,
                                start_event_id, start_fuel_l, end_fuel_l, drop_pct,
                                latitude, longitude, rule,
                            ) in alert_rows
                        ],
                    )

                # Refresh fact_trip for the processed date(s)
                target_date_key = int(local_start.format("YYYYMMDD"))
                cursor.execute(
                    """
                    INSERT INTO fact_trip
                        (trip_id, vehicle_key, driver_key, route_key, date_key,
                         start_time, end_time, distance_km, valid_fuel_used_l,
                         km_per_l, avg_speed_kmh, event_count, load_run_id)
                    SELECT COALESCE(trip_id, 'TRIP-' || vehicle_key || '-' || date_key),
                           vehicle_key,
                           driver_key,
                           MAX(route_key),
                           date_key,
                           MIN(event_time),
                           MAX(event_time),
                           SUM(distance_km),
                           SUM(fuel_consumed_l),
                           SUM(distance_km) / NULLIF(SUM(fuel_consumed_l), 0),
                           AVG(speed_kmh),
                           COUNT(*),
                           %s
                    FROM fact_telematics
                    WHERE date_key = %s
                    GROUP BY COALESCE(trip_id, 'TRIP-' || vehicle_key || '-' || date_key),
                             vehicle_key, driver_key, date_key
                    ON CONFLICT (trip_id) DO UPDATE SET
                        vehicle_key = EXCLUDED.vehicle_key,
                        driver_key = EXCLUDED.driver_key,
                        route_key = EXCLUDED.route_key,
                        date_key = EXCLUDED.date_key,
                        start_time = EXCLUDED.start_time,
                        end_time = EXCLUDED.end_time,
                        distance_km = EXCLUDED.distance_km,
                        valid_fuel_used_l = EXCLUDED.valid_fuel_used_l,
                        km_per_l = EXCLUDED.km_per_l,
                        avg_speed_kmh = EXCLUDED.avg_speed_kmh,
                        event_count = EXCLUDED.event_count,
                        load_run_id = EXCLUDED.load_run_id
                    """,
                    (run_id, target_date_key),
                )

                # Refresh fact_driver_daily for the processed date
                cursor.execute(
                    """
                    WITH daily_dist AS (
                        SELECT date_key, driver_key,
                               MAX(vehicle_key) AS vehicle_key,
                               MAX(route_key) AS route_key,
                               SUM(distance_km) AS distance_km,
                               SUM(fuel_consumed_l) AS fuel_consumed_l,
                               COUNT(*) FILTER (WHERE dq_status = 'accepted') AS accepted_events
                        FROM fact_telematics
                        WHERE date_key = %s
                        GROUP BY date_key, driver_key
                    ), daily_pen AS (
                        SELECT date_key, driver_key,
                               SUM(penalty_points) AS penalty_points,
                               COUNT(*) FILTER (WHERE signature_type = 'harsh_braking') AS hb,
                               COUNT(*) FILTER (WHERE signature_type = 'harsh_acceleration') AS ha,
                               COUNT(*) FILTER (WHERE signature_type = 'overspeed') AS os
                        FROM driving_signature_episodes
                        WHERE date_key = %s
                        GROUP BY date_key, driver_key
                    )
                    INSERT INTO fact_driver_daily
                        (driver_key, date_key, vehicle_key, route_key,
                         distance_km, fuel_consumed_l, km_per_l, accepted_events,
                         harsh_braking_count, harsh_acceleration_count, overspeed_count,
                         penalty_points, score, load_run_id)
                    SELECT dd.driver_key, dd.date_key, dd.vehicle_key, dd.route_key,
                           dd.distance_km, dd.fuel_consumed_l,
                           dd.distance_km / NULLIF(dd.fuel_consumed_l, 0),
                           dd.accepted_events,
                           COALESCE(dp.hb, 0), COALESCE(dp.ha, 0), COALESCE(dp.os, 0),
                           COALESCE(dp.penalty_points, 0),
                           CASE WHEN dd.distance_km >= 10
                                THEN GREATEST(0, 100 - 100.0 * COALESCE(dp.penalty_points, 0) / dd.distance_km)
                                ELSE NULL
                           END,
                           %s
                    FROM daily_dist dd
                    LEFT JOIN daily_pen dp USING (date_key, driver_key)
                    ON CONFLICT (driver_key, date_key) DO UPDATE SET
                        vehicle_key = EXCLUDED.vehicle_key,
                        route_key = EXCLUDED.route_key,
                        distance_km = EXCLUDED.distance_km,
                        fuel_consumed_l = EXCLUDED.fuel_consumed_l,
                        km_per_l = EXCLUDED.km_per_l,
                        accepted_events = EXCLUDED.accepted_events,
                        harsh_braking_count = EXCLUDED.harsh_braking_count,
                        harsh_acceleration_count = EXCLUDED.harsh_acceleration_count,
                        overspeed_count = EXCLUDED.overspeed_count,
                        penalty_points = EXCLUDED.penalty_points,
                        score = EXCLUDED.score,
                        load_run_id = EXCLUDED.load_run_id
                    """,
                    (target_date_key, target_date_key, run_id),
                )

            with connection, connection.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE dq_runs SET extracted_count=%s, accepted_count=%s,
                        quarantined_count=%s, duplicate_count=%s, completed_at=now()
                    WHERE run_id=%s
                    """,
                    (extracted_count, accepted_count, quarantined_count, duplicate_count, run_id),
                )
                metric_rows = []
                for rule in DQ_RULES:
                    inj = len(injected_seen[rule]) if ledger_available else None
                    det = len(detected_seen[rule])
                    fp = len(false_positive_seen[rule]) if ledger_available else None
                    tp = (det - fp) if (fp is not None) else det
                    fn = max(0, (inj - tp)) if (inj is not None) else 0
                    prec = round(100.0 * tp / det, 2) if det > 0 else None
                    rec = round(100.0 * tp / (tp + fn), 2) if (inj is not None and (tp + fn) > 0) else None
                    metric_rows.append((run_id, rule, inj, det, tp, fp, fn, prec, rec))

                execute_values(
                    cursor,
                    """
                    INSERT INTO dq_rule_metrics
                        (run_id, rule_name, injected_count, detected_count,
                         true_positive_count, false_positive_count, false_negative_count,
                         precision_pct, recall_pct)
                    VALUES %s
                    ON CONFLICT (run_id, rule_name) DO UPDATE SET
                        injected_count=EXCLUDED.injected_count,
                        detected_count=EXCLUDED.detected_count,
                        true_positive_count=EXCLUDED.true_positive_count,
                        false_positive_count=EXCLUDED.false_positive_count,
                        false_negative_count=EXCLUDED.false_negative_count,
                        precision_pct=EXCLUDED.precision_pct,
                        recall_pct=EXCLUDED.recall_pct
                    """,
                    metric_rows,
                )
            return {
                "run_id": run_id,
                "extracted_count": extracted_count,
                "accepted_count": accepted_count,
                "quarantined_count": quarantined_count,
                "duplicate_count": duplicate_count,
            }
        finally:
            connection.close()
    finally:
        mongo.close()


if HAS_AIRFLOW:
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
