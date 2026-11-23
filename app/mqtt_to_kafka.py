from __future__ import annotations

import json
import os
from pathlib import Path
import time

from kafka import KafkaProducer
import paho.mqtt.client as mqtt

READY_FILE = Path("/tmp/mqtt-bridge-ready")


def main() -> None:
    bootstrap = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")
    producer = KafkaProducer(
        bootstrap_servers=bootstrap,
        key_serializer=lambda key: key.encode("utf-8"),
        value_serializer=lambda value: json.dumps(value, separators=(",", ":")).encode("utf-8"),
        retries=10,
        request_timeout_ms=30000,
        max_in_flight_requests_per_connection=1,
    )
    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id="pid4b-mqtt-kafka-bridge",
        manual_ack=True,
    )

    def on_connect(client: mqtt.Client, userdata: object, flags: object, reason_code: object, properties: object) -> None:
        if reason_code.is_failure:
            raise RuntimeError(f"MQTT connection failed: {reason_code}")
        result, _ = client.subscribe("fleet/+/telemetry", qos=1)
        if result != mqtt.MQTT_ERR_SUCCESS:
            raise RuntimeError(f"MQTT subscribe failed with code {result}")

    def on_subscribe(
        client: mqtt.Client,
        userdata: object,
        mid: int,
        reason_code_list: list[object],
        properties: object,
    ) -> None:
        if any(reason_code.is_failure for reason_code in reason_code_list):
            raise RuntimeError(f"MQTT subscription rejected: {reason_code_list}")
        READY_FILE.touch()

    def on_disconnect(
        client: mqtt.Client,
        userdata: object,
        disconnect_flags: object,
        reason_code: object,
        properties: object,
    ) -> None:
        READY_FILE.unlink(missing_ok=True)

    def on_message(client: mqtt.Client, userdata: object, message: mqtt.MQTTMessage) -> None:
        try:
            value = json.loads(message.payload.decode("utf-8"))
            producer.send("telematics.raw", key=value["device_id"], value=value).get(timeout=30)
            client.ack(message.mid, message.qos)
        except Exception:
            client.disconnect()
            raise

    client.on_connect = on_connect
    client.on_subscribe = on_subscribe
    client.on_disconnect = on_disconnect
    client.on_message = on_message
    while True:
        try:
            client.connect(os.getenv("MQTT_HOST", "mqtt"), int(os.getenv("MQTT_PORT", "1883")), 60)
            client.loop_forever()
        except Exception as error:
            print(f"Bridge disconnected; retrying after error: {error}", flush=True)
            time.sleep(2)


if __name__ == "__main__":
    main()
