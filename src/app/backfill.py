from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import random
import time
from typing import Any

import psycopg2
from pymongo import MongoClient
from pymongo.errors import AutoReconnect, BulkWriteError, ConnectionFailure, NetworkTimeout

from app.domain import WIB, inject_anomalies, make_event
from dags.fleet_daily import load_fleet_day


def _insert_batch_idempotent(collection: Any, docs: list[dict[str, Any]]) -> None:
    """Fast idempotent batch insert ignoring duplicate-key (11000) errors on reruns."""
    if not docs:
        return
    for attempt in range(1, 4):
        try:
            collection.insert_many(docs, ordered=False)
            return
        except BulkWriteError as exc:
            write_errors = exc.details.get("writeErrors", [])
            non_dup = [err for err in write_errors if err.get("code") != 11000]
            if not non_dup:
                return
            raise
        except (AutoReconnect, NetworkTimeout, ConnectionFailure):
            if attempt >= 3:
                raise
            time.sleep(2 * attempt)


def _rate(name: str, default: str) -> float:
    return float(os.getenv(name, default))


def build_day_ticks(simulated_hours: int = 8, cruise_step_seconds: int = 30) -> list[int]:
    """Generate simulated seconds within a day:
    - Ticks 0..89 at 1-second resolution (captures deterministic harsh events at 20..28
      and 30-second stopped fuel-drop episode at 40..69 with 1s gap <= 10s).
    - Ticks 90..(simulated_hours*3600) at cruise_step_seconds resolution (<=120s so
      Haversine distance and moving fuel consumption accumulate accurately across ~450 km/day).
    """
    fine_ticks = list(range(0, 90, 1))
    cruise_ticks = list(range(90, simulated_hours * 3600 + 1, cruise_step_seconds))
    return fine_ticks + cruise_ticks


def run_backfill(
    days: int = 7,
    seed: int = 42,
    simulated_hours: int = 8,
    cruise_step_seconds: int = 30,
    scenario: str = "demo",
    force: bool = False,
) -> dict[str, Any]:
    pg_conn = psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "postgres"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB", "fleet_warehouse"),
        user=os.getenv("POSTGRES_USER", "fleet_app"),
        password=os.environ["POSTGRES_PASSWORD"],
        connect_timeout=5,
    )
    try:
        with pg_conn.cursor() as cur:
            cur.execute("SELECT COUNT(DISTINCT date_key) FROM fact_driver_daily")
            existing_days = int(cur.fetchone()[0] or 0)
            if existing_days >= days and not force:
                print(
                    f"Warehouse already contains {existing_days} days in fact_driver_daily; "
                    "skipping backfill (use --force to regenerate).",
                    flush=True,
                )
                return {"status": "skipped", "existing_days": existing_days}
            if force:
                cur.execute(
                    "TRUNCATE fact_telematics, fact_trip, fact_driving_events, "
                    "fact_fuel_alerts, fact_driver_daily, dq_audit, dq_rule_metrics, dq_runs, "
                    "realtime_fuel_alerts RESTART IDENTITY CASCADE"
                )
                pg_conn.commit()
    finally:
        pg_conn.close()

    rates = {
        "missing": _rate("SIMULATOR_MISSING_RATE", "0.01"),
        "duplicate": _rate("SIMULATOR_DUPLICATE_RATE", "0.01"),
        "gps_jump": _rate("SIMULATOR_GPS_JUMP_RATE", "0.01"),
        "out_of_order": _rate("SIMULATOR_OUT_OF_ORDER_RATE", "0.02"),
    }
    ledger_path = Path(os.getenv("INJECTION_LEDGER", "/data/injection-ledger.jsonl"))
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_dir = Path(os.getenv("SIMULATOR_MANIFEST_DIR", "/data/manifests"))
    manifest_dir.mkdir(parents=True, exist_ok=True)

    mongo = MongoClient(
        os.getenv(
            "MONGO_URI",
            "mongodb://fleet_app:change-me-mongo-locally@mongo:27017/?authSource=admin",
        ),
        serverSelectionTimeoutMS=30000,
        connectTimeoutMS=60000,
        socketTimeoutMS=120000,
    )
    database = mongo[os.getenv("MONGO_DATABASE", "fleet")]
    raw_events = database.raw_events
    if force:
        raw_events.delete_many({})
        if ledger_path.exists():
            ledger_path.unlink()
    raw_events.create_index(
        [("source.topic", 1), ("source.partition", 1), ("source.offset", 1)],
        unique=True,
    )
    raw_events.create_index([("payload.timestamp", 1)])

    local_today = datetime.now(timezone.utc).astimezone(WIB).date()
    start_date = local_today - timedelta(days=days - 1)
    day_ticks = build_day_ticks(
        simulated_hours=simulated_hours,
        cruise_step_seconds=cruise_step_seconds,
    )

    started_wall = time.monotonic()
    total_base = 0
    total_duplicates = 0
    injected_totals = {k: 0 for k in rates}
    etl_summaries = []

    # Use partition -1 so morning backfill (00:00..08:00 WIB) always orders before live afternoon Kafka partition 0
    backfill_partition = -1
    next_offset = 1_000_000

    with ledger_path.open("a", encoding="utf-8") as ledger_file:
        for day_index in range(days):
            target_date = start_date + timedelta(days=day_index)
            local_midnight = datetime(
                target_date.year, target_date.month, target_date.day, 0, 0, 0, tzinfo=WIB
            )
            utc_day_start = local_midnight.astimezone(timezone.utc)
            day_seed = seed + day_index * 10_007
            last_valid_ts: dict[int, datetime] = {}
            docs: list[dict[str, Any]] = []

            for tick_idx, day_sec in enumerate(day_ticks):
                event_time = utc_day_start + timedelta(seconds=day_sec)
                # Keep tick 0 and stopped fuel-drop window (40..69) free of structural
                # timestamp/coordinate corruption so baseline & fuel-drop continuity are clean
                allow_anomalies = tick_idx > 0 and not (40 <= day_sec <= 69)
                active_rates = rates if allow_anomalies else {k: 0.0 for k in rates}

                for vehicle_number in range(1, 21):
                    global_seq = day_index * 86_400 + day_sec
                    event = make_event(
                        vehicle_number,
                        global_seq,
                        event_time,
                        day_seed,
                        scenario,
                    )
                    injected, labels = inject_anomalies(
                        event,
                        random.Random(day_seed + vehicle_number * 1_000_003 + day_sec),
                        active_rates,
                    )
                    if "out_of_order" in labels and vehicle_number in last_valid_ts:
                        prev_ts = last_valid_ts[vehicle_number]
                        ooo_ts = max(
                            utc_day_start,
                            prev_ts - timedelta(seconds=2),
                        )
                        if ooo_ts < prev_ts:
                            injected["timestamp"] = ooo_ts.isoformat().replace("+00:00", "Z")
                        else:
                            labels = [lb for lb in labels if lb != "out_of_order"]
                            injected["timestamp"] = event["timestamp"]

                    if "out_of_order" not in labels and "gps_jump" not in labels:
                        last_valid_ts[vehicle_number] = event_time

                    docs.append(
                        {
                            "payload": injected,
                            "source": {
                                "topic": "telematics.raw",
                                "partition": backfill_partition,
                                "offset": next_offset,
                                "received_at": int(event_time.timestamp() * 1000),
                            },
                        }
                    )
                    next_offset += 1
                    total_base += 1

                    if "duplicate" in labels:
                        docs.append(
                            {
                                "payload": injected,
                                "source": {
                                    "topic": "telematics.raw",
                                    "partition": backfill_partition,
                                    "offset": next_offset,
                                    "received_at": int(event_time.timestamp() * 1000) + 5,
                                },
                            }
                        )
                        next_offset += 1
                        total_duplicates += 1

                    if labels:
                        for lb in labels:
                            if lb in injected_totals:
                                injected_totals[lb] += 1
                        ledger_file.write(
                            json.dumps(
                                {
                                    "event_id": event["event_id"],
                                    "device_id": event["device_id"],
                                    "sequence_no": global_seq,
                                    "labels": labels,
                                }
                            )
                            + "\n"
                        )

                    if len(docs) >= 2000:
                        _insert_batch_idempotent(raw_events, docs)
                        docs.clear()

            if docs:
                _insert_batch_idempotent(raw_events, docs)
                docs.clear()
            ledger_file.flush()

            run_id = f"backfill-{target_date.isoformat()}"
            summary = load_fleet_day(
                data_interval_start=local_midnight,
                run_id=run_id,
            )
            etl_summaries.append({"local_date": target_date.isoformat(), **summary})
            print(
                f"[Backfill] Loaded {target_date.isoformat()} -> "
                f"extracted={summary['extracted_count']} accepted={summary['accepted_count']} "
                f"quarantined={summary['quarantined_count']} duplicate={summary['duplicate_count']}",
                flush=True,
            )

    mongo.close()
    elapsed_wall = round(time.monotonic() - started_wall, 2)
    manifest = {
        "run_id": f"backfill-7d-{start_date.isoformat()}-to-{local_today.isoformat()}",
        "status": "completed",
        "mode": "backfill_7d",
        "scenario": scenario,
        "seed": seed,
        "days": days,
        "start_local_date": start_date.isoformat(),
        "end_local_date": local_today.isoformat(),
        "device_count": 20,
        "simulated_hours_per_day": simulated_hours,
        "cruise_step_seconds": cruise_step_seconds,
        "full_1hz_equivalent_events_7d": 20 * 7 * 86_400,
        "published_base_events": total_base,
        "published_duplicate_messages": total_duplicates,
        "injected_counts_by_rule": injected_totals,
        "wall_duration_seconds": elapsed_wall,
        "etl_runs": etl_summaries,
    }
    manifest_path = manifest_dir / "backfill-7d.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate 7-day historical telemetry into MongoDB and run daily Pandas ETL into PostgreSQL warehouse."
    )
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--seed", type=int, default=int(os.getenv("SIMULATOR_SEED", "42")))
    parser.add_argument("--simulated-hours", type=int, default=8)
    parser.add_argument("--cruise-step-seconds", type=int, default=30)
    parser.add_argument("--scenario", choices=("demo", "nominal"), default="demo")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    result = run_backfill(
        days=args.days,
        seed=args.seed,
        simulated_hours=args.simulated_hours,
        cruise_step_seconds=args.cruise_step_seconds,
        scenario=args.scenario,
        force=args.force,
    )
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
