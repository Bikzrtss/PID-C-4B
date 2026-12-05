from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable
from datetime import datetime, timezone

from pyspark.sql import DataFrame, Row, SparkSession
from pyspark.sql.functions import (
    avg,
    col,
    count,
    from_json,
    lit,
    max_by,
    to_timestamp,
    window,
)
from pyspark.sql.types import DoubleType, StringType, StructField, StructType

READY_FILE = Path("/tmp/spark-stream-ready")

EVENT_SCHEMA = StructType([
    StructField("event_id", StringType()),
    StructField("device_id", StringType()),
    StructField("vehicle_id", StringType()),
    StructField("timestamp", StringType()),
    StructField("data", StructType([
        StructField("lat", DoubleType()),
        StructField("lon", DoubleType()),
        StructField("speed_kmh", DoubleType()),
        StructField("fuel_l", DoubleType()),
        StructField("fuel_pct", DoubleType()),
        StructField("engine_temp_c", DoubleType()),
        StructField("rpm", DoubleType()),
        StructField("accel_ms2", DoubleType()),
    ])),
])


def _write_windows(partition: Iterable[Row]) -> None:
    import psycopg2
    from psycopg2.extras import execute_values

    rows = [
        (
            row.window_minutes,
            row.window_start,
            row.window_end,
            row.vehicle_id,
            row.avg_speed_kmh,
            getattr(row, "last_speed_kmh", row.avg_speed_kmh),
            row.event_count,
        )
        for row in partition
    ]
    if not rows:
        return
    connection = psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "postgres"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB", "fleet_warehouse"),
        user=os.getenv("POSTGRES_USER", "fleet_app"),
        password=os.environ["POSTGRES_PASSWORD"],
    )
    try:
        with connection, connection.cursor() as cursor:
            execute_values(
                cursor,
                """
                INSERT INTO realtime_windows
                    (window_minutes, window_start, window_end, vehicle_id,
                     avg_speed_kmh, last_speed_kmh, event_count, updated_at)
                VALUES %s
                ON CONFLICT (window_minutes, window_start, window_end, vehicle_id)
                DO UPDATE SET avg_speed_kmh = EXCLUDED.avg_speed_kmh,
                              last_speed_kmh = EXCLUDED.last_speed_kmh,
                              event_count = EXCLUDED.event_count,
                              updated_at = now()
                """,
                [(*row, datetime.now(timezone.utc)) for row in rows],
            )
    finally:
        connection.close()


def _persist_events(partition: Iterable[Row]) -> None:
    import math
    from uuid import NAMESPACE_URL, uuid5

    import psycopg2
    from psycopg2.extras import execute_values

    rows = list(partition)
    if not rows:
        return

    fuel_mode = os.getenv("FUEL_DROP_MODE", "relatif_fuel_awal")
    connection = psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "postgres"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB", "fleet_warehouse"),
        user=os.getenv("POSTGRES_USER", "fleet_app"),
        password=os.environ["POSTGRES_PASSWORD"],
    )
    try:
        with connection, connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT vehicle_id, last_event_id, last_event_time, last_fuel_l,
                       last_latitude, last_longitude, stop_start_time,
                       stop_start_event_id, stop_start_fuel_l,
                       stop_start_latitude, stop_start_longitude, alert_emitted
                FROM fuel_monitor_state
                FOR UPDATE
                """
            )
            states: dict[str, list] = {
                r[0]: list(r) for r in cursor.fetchall()
            }
            latest_by_vehicle: dict[str, tuple] = {}
            signature_rows: list[tuple] = []
            fuel_alert_rows: list[tuple] = []

            for row in rows:
                event_time = row.event_time
                if event_time is not None and event_time.tzinfo is None:
                    event_time = event_time.replace(tzinfo=timezone.utc)
                vid = row.vehicle_id
                prev_latest = latest_by_vehicle.get(vid)
                if prev_latest is None or event_time > prev_latest[2]:
                    latest_by_vehicle[vid] = (
                        vid,
                        row.event_id,
                        event_time,
                        row.latitude,
                        row.longitude,
                        row.speed_kmh,
                        row.fuel_l,
                    )
                if row.speed_kmh is not None and row.accel_ms2 is not None:
                    if row.accel_ms2 < -3.5:
                        signature_rows.append((row.event_id, "harsh_braking", vid, event_time, row.accel_ms2, -3.5))
                    if row.accel_ms2 > 3.0:
                        signature_rows.append((row.event_id, "harsh_acceleration", vid, event_time, row.accel_ms2, 3.0))
                    if row.speed_kmh > 90.0:
                        signature_rows.append((row.event_id, "overspeed", vid, event_time, row.speed_kmh, 90.0))

                if (
                    row.fuel_l is None
                    or row.latitude is None
                    or row.longitude is None
                    or row.speed_kmh is None
                    or not math.isfinite(row.fuel_l)
                    or not math.isfinite(row.latitude)
                    or not math.isfinite(row.longitude)
                    or not 0 <= row.speed_kmh <= 160
                    or not -90 <= row.latitude <= 90
                    or not -180 <= row.longitude <= 180
                    or row.fuel_l < 0
                ):
                    continue

                state = states.get(vid)
                if state is None:
                    states[vid] = [
                        vid,
                        row.event_id,
                        event_time,
                        row.fuel_l,
                        row.latitude,
                        row.longitude,
                        event_time if row.speed_kmh <= 1.0 else None,
                        row.event_id if row.speed_kmh <= 1.0 else None,
                        row.fuel_l if row.speed_kmh <= 1.0 else None,
                        row.latitude if row.speed_kmh <= 1.0 else None,
                        row.longitude if row.speed_kmh <= 1.0 else None,
                        False,
                    ]
                    continue

                (
                    _, last_event_id, last_event_time, last_fuel, last_lat, last_lon,
                    stop_start_time, stop_start_event_id, stop_start_fuel,
                    stop_start_lat, stop_start_lon, alert_emitted,
                ) = state
                if last_event_time is not None and event_time <= last_event_time:
                    continue
                gap_seconds = (
                    (event_time - last_event_time).total_seconds()
                    if last_event_time is not None
                    else float("inf")
                )
                if (
                    row.speed_kmh > 1.0
                    or gap_seconds > 10
                    or last_fuel is None
                    or row.fuel_l > last_fuel
                ):
                    stop_start_time = event_time if row.speed_kmh <= 1.0 else None
                    stop_start_event_id = row.event_id if row.speed_kmh <= 1.0 else None
                    stop_start_fuel = row.fuel_l if row.speed_kmh <= 1.0 else None
                    stop_start_lat, stop_start_lon = row.latitude, row.longitude
                    alert_emitted = False
                else:
                    if stop_start_time is None or stop_start_lat is None or stop_start_lon is None:
                        stop_start_time = event_time
                        stop_start_event_id = row.event_id
                        stop_start_fuel = row.fuel_l
                        stop_start_lat, stop_start_lon = row.latitude, row.longitude
                        alert_emitted = False
                    else:
                        distance_from_start_m = _haversine_m(
                            stop_start_lat, stop_start_lon, row.latitude, row.longitude
                        )
                        if distance_from_start_m > 30 or (
                            (event_time - stop_start_time).total_seconds() > 300
                        ):
                            stop_start_time = event_time
                            stop_start_event_id = row.event_id
                            stop_start_fuel = row.fuel_l
                            stop_start_lat, stop_start_lon = row.latitude, row.longitude
                            alert_emitted = False

                    duration = (event_time - stop_start_time).total_seconds()
                    try:
                        vnum = int(str(vid).split("-")[-1])
                    except ValueError:
                        vnum = 0
                    tank_cap = 300.0 + (vnum % 5) * 20.0
                    denom = (
                        tank_cap
                        if fuel_mode == "relatif_kapasitas"
                        else (stop_start_fuel or 0.0)
                    )
                    if (
                        not alert_emitted
                        and duration > 0
                        and duration <= 300
                        and stop_start_fuel is not None
                        and stop_start_fuel > 0
                        and denom > 0
                        and (stop_start_fuel - row.fuel_l) / denom > 0.10
                    ):
                        alert_id = str(uuid5(NAMESPACE_URL, f"pid4b:fuel:{vid}:{stop_start_event_id}"))
                        drop_pct = 100.0 * (stop_start_fuel - row.fuel_l) / denom
                        rule_desc = (
                            f"stopped fuel decrease >10% ({fuel_mode}) within 5 minutes"
                        )
                        fuel_alert_rows.append((
                            alert_id, vid, event_time,
                            stop_start_event_id, stop_start_fuel, row.fuel_l,
                            drop_pct, row.latitude, row.longitude, rule_desc,
                        ))
                        alert_emitted = True

                states[vid] = [
                    vid, row.event_id, event_time, row.fuel_l, row.latitude, row.longitude,
                    stop_start_time, stop_start_event_id, stop_start_fuel,
                    stop_start_lat, stop_start_lon, alert_emitted,
                ]

            if latest_by_vehicle:
                execute_values(
                    cursor,
                    """
                    INSERT INTO realtime_latest
                        (vehicle_id, event_id, event_time, latitude, longitude,
                         speed_kmh, fuel_l, received_at)
                    VALUES %s
                    ON CONFLICT (vehicle_id) DO UPDATE
                    SET event_id = EXCLUDED.event_id, event_time = EXCLUDED.event_time,
                        latitude = EXCLUDED.latitude, longitude = EXCLUDED.longitude,
                        speed_kmh = EXCLUDED.speed_kmh, fuel_l = EXCLUDED.fuel_l,
                        received_at = now()
                    WHERE EXCLUDED.event_time > realtime_latest.event_time
                    """,
                    [(*vals, datetime.now(timezone.utc)) for vals in latest_by_vehicle.values()],
                )
            if signature_rows:
                execute_values(
                    cursor,
                    """
                    INSERT INTO realtime_signatures
                        (event_id, signature_type, vehicle_id, event_time,
                         measured_value, threshold_value)
                    VALUES %s
                    ON CONFLICT (event_id, signature_type) DO NOTHING
                    """,
                    signature_rows,
                )
            if fuel_alert_rows:
                execute_values(
                    cursor,
                    """
                    INSERT INTO realtime_fuel_alerts
                        (alert_id, vehicle_id, detected_at, start_event_id,
                         start_fuel_l, end_fuel_l, drop_pct, latitude,
                         longitude, rule)
                    VALUES %s
                    ON CONFLICT (alert_id) DO NOTHING
                    """,
                    fuel_alert_rows,
                )
            if states:
                execute_values(
                    cursor,
                    """
                    INSERT INTO fuel_monitor_state
                        (vehicle_id, last_event_id, last_event_time, last_fuel_l,
                         last_latitude, last_longitude, stop_start_time,
                         stop_start_event_id, stop_start_fuel_l,
                         stop_start_latitude, stop_start_longitude, alert_emitted)
                    VALUES %s
                    ON CONFLICT (vehicle_id) DO UPDATE SET
                        last_event_id = EXCLUDED.last_event_id,
                        last_event_time = EXCLUDED.last_event_time,
                        last_fuel_l = EXCLUDED.last_fuel_l,
                        last_latitude = EXCLUDED.last_latitude,
                        last_longitude = EXCLUDED.last_longitude,
                        stop_start_time = EXCLUDED.stop_start_time,
                        stop_start_event_id = EXCLUDED.stop_start_event_id,
                        stop_start_fuel_l = EXCLUDED.stop_start_fuel_l,
                        stop_start_latitude = EXCLUDED.stop_start_latitude,
                        stop_start_longitude = EXCLUDED.stop_start_longitude,
                        alert_emitted = EXCLUDED.alert_emitted
                    """,
                    list(states.values()),
                )
    finally:
        connection.close()


def _haversine_m(lat_a: float | None, lon_a: float | None, lat_b: float, lon_b: float) -> float:
    from math import asin, cos, radians, sin, sqrt

    if lat_a is None or lon_a is None:
        return float("inf")
    lat1, lat2 = radians(lat_a), radians(lat_b)
    delta_lat = lat2 - lat1
    delta_lon = radians(lon_b - lon_a)
    value = sin(delta_lat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(delta_lon / 2) ** 2
    return 6_371_000 * 2 * asin(sqrt(value))


def _windows(stream: DataFrame, minutes: int):
    windowed = (
        stream
        .groupBy(window(col("event_time"), f"{minutes} minutes"), col("vehicle_id"))
        .agg(
            avg("speed_kmh").alias("avg_speed_kmh"),
            max_by(col("speed_kmh"), col("event_time")).alias("last_speed_kmh"),
            count("*").alias("event_count"),
        )
        .select(
            lit(minutes).alias("window_minutes"),
            col("window.start").alias("window_start"),
            col("window.end").alias("window_end"),
            col("vehicle_id"),
            col("avg_speed_kmh"),
            col("last_speed_kmh"),
            col("event_count"),
        )
    )
    query = (
        windowed.writeStream
        .outputMode("update")
        .foreachBatch(lambda batch, _: batch.repartition("vehicle_id").foreachPartition(_write_windows))
        .option("checkpointLocation", f"/checkpoints/windows-{minutes}")
        .trigger(processingTime="5 seconds")
        .start()
    )
    return query


def main() -> None:
    spark = (
        SparkSession.builder
        .appName("pid4b-fleet-stream")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.sql.shuffle.partitions", "2")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")
    kafka = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092"))
        .option("subscribe", "telematics.raw")
        .option("startingOffsets", "earliest")
        .option("failOnDataLoss", "false")
        .load()
    )
    parsed = kafka.select(from_json(col("value").cast("string"), EVENT_SCHEMA).alias("event"))
    stream = (
        parsed.select(
            col("event.event_id").alias("event_id"),
            col("event.device_id").alias("device_id"),
            col("event.vehicle_id").alias("vehicle_id"),
            to_timestamp(col("event.timestamp")).alias("event_time"),
            col("event.data.lat").alias("latitude"),
            col("event.data.lon").alias("longitude"),
            col("event.data.speed_kmh").alias("speed_kmh"),
            col("event.data.fuel_l").alias("fuel_l"),
            col("event.data.accel_ms2").alias("accel_ms2"),
        )
        .filter(
            col("event_id").isNotNull()
            & col("vehicle_id").isNotNull()
            & col("event_time").isNotNull()
            & (col("latitude").isNull() | col("latitude").between(-90, 90))
            & (col("longitude").isNull() | col("longitude").between(-180, 180))
            & (col("speed_kmh").isNull() | col("speed_kmh").between(0, 160))
            & (col("fuel_l").isNull() | col("fuel_l").between(0, 400))
        )
        .withWatermark("event_time", "120 seconds")
        .dropDuplicates(["event_id"])
    )

    _queries = [
        _windows(stream.filter(col("speed_kmh").isNotNull()), 1),
        _windows(stream.filter(col("speed_kmh").isNotNull()), 15),
        (
            stream.writeStream
            .outputMode("append")
            .foreachBatch(
                lambda batch, _: batch.repartition("vehicle_id")
                .sortWithinPartitions("vehicle_id", "event_time")
                .foreachPartition(_persist_events)
            )
            .option("checkpointLocation", "/checkpoints/signatures")
            .trigger(processingTime="2 seconds")
            .start()
        ),
    ]
    READY_FILE.touch()
    spark.streams.awaitAnyTermination()


if __name__ == "__main__":
    main()
