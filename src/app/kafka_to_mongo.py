from __future__ import annotations

import json
import os

from kafka import KafkaConsumer
from kafka.errors import CommitFailedError
from pymongo import MongoClient, UpdateOne


def main() -> None:
    mongo = MongoClient(
        os.getenv("MONGO_URI", "mongodb://fleet_app:change-me-mongo-locally@mongo:27017/?authSource=admin"),
        serverSelectionTimeoutMS=5000,
    )
    database = mongo[os.getenv("MONGO_DATABASE", "fleet")]
    raw_events = database.raw_events
    raw_invalid = database.raw_invalid
    raw_events.create_index(
        [("source.topic", 1), ("source.partition", 1), ("source.offset", 1)],
        unique=True,
    )
    raw_invalid.create_index(
        [("source.topic", 1), ("source.partition", 1), ("source.offset", 1)],
        unique=True,
    )

    consumer = KafkaConsumer(
        "telematics.raw",
        bootstrap_servers=os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092"),
        group_id="pid4b-mongo-raw-writer",
        enable_auto_commit=False,
        auto_offset_reset="earliest",
        max_poll_records=100,
    )
    try:
        while True:
            batches = consumer.poll(timeout_ms=1000, max_records=500)
            valid_ops: list[UpdateOne] = []
            invalid_ops: list[UpdateOne] = []
            for messages in batches.values():
                for message in messages:
                    source = {
                        "topic": message.topic,
                        "partition": message.partition,
                        "offset": message.offset,
                        "received_at": message.timestamp,
                    }
                    key = {
                        "source.topic": message.topic,
                        "source.partition": message.partition,
                        "source.offset": message.offset,
                    }
                    try:
                        payload = json.loads(message.value.decode("utf-8"))
                        collection = raw_events
                        document = {"payload": payload, "source": source}
                    except (UnicodeDecodeError, json.JSONDecodeError) as error:
                        collection = raw_invalid
                        document = {
                            "payload_text": message.value.decode("utf-8", errors="replace"),
                            "parse_error": str(error),
                            "source": source,
                        }
                    operation = UpdateOne(key, {"$setOnInsert": document}, upsert=True)
                    (valid_ops if collection is raw_events else invalid_ops).append(operation)
            if valid_ops:
                raw_events.bulk_write(valid_ops, ordered=False)
            if invalid_ops:
                raw_invalid.bulk_write(invalid_ops, ordered=False)
            if batches:
                try:
                    consumer.commit()
                except CommitFailedError:
                    pass
    finally:
        consumer.close()
        mongo.close()


if __name__ == "__main__":
    main()
