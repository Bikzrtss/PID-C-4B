from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import random
import time
from uuid import uuid4

import paho.mqtt.client as mqtt

from app.domain import inject_anomalies, make_event


def _rate(name: str) -> float:
    return float(os.getenv(name, "0"))


def _write_manifest(path: Path, manifest: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(".tmp")
    temporary_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    temporary_path.replace(path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Publish deterministic simulated truck telemetry over MQTT.")
    parser.add_argument("--duration-seconds", type=int, default=0, help="Simulated duration; 0 runs continuously.")
    parser.add_argument("--tick-delay", type=float, default=float(os.getenv("SIMULATOR_TICK_DELAY", "1")))
    parser.add_argument("--seed", type=int, default=int(os.getenv("SIMULATOR_SEED", "42")))
    parser.add_argument(
        "--scenario",
        choices=("demo", "nominal"),
        default=os.getenv("SIMULATOR_SCENARIO", "demo"),
        help="demo includes deterministic harsh-driving and stopped fuel-drop scenarios",
    )
    parser.add_argument("--start-at", help="ISO-8601 UTC event-time start for reproducible replay.")
    args = parser.parse_args()
    if args.duration_seconds < 0 or args.tick_delay < 0:
        parser.error("duration and tick delay must be non-negative")

    host = os.getenv("MQTT_HOST", "mqtt")
    port = int(os.getenv("MQTT_PORT", "1883"))
    try:
        start = (
            datetime.fromisoformat(args.start_at.replace("Z", "+00:00"))
            if args.start_at
            else datetime.now(timezone.utc).replace(microsecond=0)
        )
    except ValueError as error:
        parser.error(f"--start-at must be an ISO-8601 datetime: {error}")
    if start.tzinfo is None:
        parser.error("--start-at must include a timezone, preferably Z")
    start = start.astimezone(timezone.utc)
    rates = {
        "missing": _rate("SIMULATOR_MISSING_RATE"),
        "duplicate": _rate("SIMULATOR_DUPLICATE_RATE"),
        "gps_jump": _rate("SIMULATOR_GPS_JUMP_RATE"),
        "out_of_order": _rate("SIMULATOR_OUT_OF_ORDER_RATE"),
    }
    if any(not 0 <= rate <= 1 for rate in rates.values()):
        parser.error("all anomaly rates must be between 0 and 1")
    ledger_path = Path(os.getenv("INJECTION_LEDGER", "/data/injection-ledger.jsonl"))
    run_id = uuid4().hex
    manifest_path = Path(os.getenv(
        "SIMULATOR_MANIFEST_DIR", "/data/manifests"
    )) / f"{run_id}.json"
    started_at = datetime.now(timezone.utc)
    started_monotonic = time.monotonic()
    manifest = {
        "run_id": run_id,
        "status": "running",
        "scenario": args.scenario,
        "seed": args.seed,
        "device_count": 20,
        "event_time_start_utc": start.isoformat().replace("+00:00", "Z"),
        "event_time_end_exclusive_utc": (
            (start + timedelta(seconds=args.duration_seconds))
            .isoformat()
            .replace("+00:00", "Z")
            if args.duration_seconds
            else None
        ),
        "requested_duration_seconds": args.duration_seconds or None,
        "tick_delay_seconds": args.tick_delay,
        "injection_rates": rates,
        "expected_base_events": 20 * args.duration_seconds if args.duration_seconds else None,
        "published_base_events": 0,
        "published_duplicate_messages": 0,
        "started_at_utc": started_at.isoformat().replace("+00:00", "Z"),
    }
    _write_manifest(manifest_path, manifest)
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"pid4b-simulator-{run_id[:8]}")
    tick = 0
    loop_started = False
    status = "failed"
    try:
        client.connect(host, port, keepalive=60)
        client.loop_start()
        loop_started = True
        ledger_path.parent.mkdir(parents=True, exist_ok=True)
        with ledger_path.open("a", encoding="utf-8") as ledger:
            last_valid_ts: dict[int, datetime] = {}
            while args.duration_seconds == 0 or tick < args.duration_seconds:
                tick_started = time.monotonic()
                event_time = start + timedelta(seconds=tick)
                pending = []
                allow_anomalies = tick > 0 and not (args.scenario == "demo" and 40 <= tick <= 69)
                active_rates = rates if allow_anomalies else {k: 0.0 for k in rates}
                for vehicle_number in range(1, 21):
                    event = make_event(vehicle_number, tick, event_time, args.seed, args.scenario)
                    injected, labels = inject_anomalies(
                        event,
                        random.Random(args.seed + vehicle_number * 1_000_003 + tick),
                        active_rates,
                    )
                    if "out_of_order" in labels and vehicle_number in last_valid_ts:
                        prev_ts = last_valid_ts[vehicle_number]
                        ooo_ts = prev_ts - timedelta(seconds=2)
                        injected["timestamp"] = ooo_ts.isoformat().replace("+00:00", "Z")
                    if "out_of_order" not in labels and "gps_jump" not in labels:
                        last_valid_ts[vehicle_number] = event_time
                    info = client.publish(
                        f"fleet/{injected['device_id']}/telemetry",
                        json.dumps(injected, separators=(",", ":")),
                        qos=1,
                    )
                    if info.rc != mqtt.MQTT_ERR_SUCCESS:
                        raise RuntimeError(
                            f"MQTT publish failed for {injected['event_id']}: {info.rc}"
                        )
                    duplicate_info = None
                    if "duplicate" in labels:
                        duplicate_info = client.publish(
                            f"fleet/{injected['device_id']}/telemetry",
                            json.dumps(injected, separators=(",", ":")),
                            qos=1,
                        )
                        if duplicate_info.rc != mqtt.MQTT_ERR_SUCCESS:
                            raise RuntimeError(
                                f"MQTT duplicate publish failed for {injected['event_id']}: "
                                f"{duplicate_info.rc}"
                            )
                    pending.append((event, labels, injected, info, duplicate_info))

                for event, labels, injected, info, duplicate_info in pending:
                    info.wait_for_publish(timeout=10)
                    if not info.is_published():
                        raise RuntimeError(f"MQTT publish timed out for {injected['event_id']}")
                    if duplicate_info is not None:
                        duplicate_info.wait_for_publish(timeout=10)
                        if not duplicate_info.is_published():
                            raise RuntimeError(
                                f"MQTT duplicate publish timed out for {injected['event_id']}"
                            )
                        manifest["published_duplicate_messages"] += 1
                    manifest["published_base_events"] += 1
                    if labels:
                        ledger.write(json.dumps({
                            "event_id": event["event_id"],
                            "device_id": event["device_id"],
                            "sequence_no": tick,
                            "labels": labels,
                        }) + "\n")
                ledger.flush()
                tick += 1
                if tick % 60 == 0:
                    _write_manifest(manifest_path, manifest)
                remaining = args.tick_delay - (time.monotonic() - tick_started)
                if remaining > 0:
                    time.sleep(remaining)
        status = "completed"
    except KeyboardInterrupt:
        status = "stopped"
        raise
    except Exception as error:
        manifest["error"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        manifest["status"] = status
        manifest["completed_at_utc"] = datetime.now(timezone.utc).isoformat().replace(
            "+00:00", "Z"
        )
        elapsed = time.monotonic() - started_monotonic
        manifest["wall_duration_seconds"] = round(elapsed, 2)
        manifest["published_base_events_per_second"] = (
            round(manifest["published_base_events"] / elapsed, 2)
            if elapsed > 0
            else None
        )
        _write_manifest(manifest_path, manifest)
        if loop_started:
            client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()
