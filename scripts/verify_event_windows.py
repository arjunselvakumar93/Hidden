"""Exercise out-of-order and late event-time handling using isolated Kafka test topics."""

import argparse
from datetime import datetime, timedelta, timezone
import json
import time
from uuid import uuid4

from confluent_kafka import Consumer, Producer
from confluent_kafka.admin import AdminClient, NewTopic
from services.config import KAFKA
from services.kafka_io import publish

SOURCE = "pipeline.window.test"
TUMBLING = "pipeline.window.tumbling.test"
SLIDING = "pipeline.window.sliding.test"


def create_topics():
    admin = AdminClient({"bootstrap.servers": KAFKA})
    existing = admin.list_topics(timeout=10).topics
    topics = [
        NewTopic(topic, num_partitions=1, replication_factor=1)
        for topic in (SOURCE, TUMBLING, SLIDING)
        if topic not in existing
    ]
    for result in admin.create_topics(topics).values():
        result.result(20)


def verify():
    producer = Producer({"bootstrap.servers": KAFKA, "enable.idempotence": True})
    consumer = Consumer(
        {
            "bootstrap.servers": KAFKA,
            "group.id": f"hidden-window-audit-{uuid4().hex}",
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
        }
    )
    marker = f"window-fixture-{uuid4().hex}"
    base = datetime.now(timezone.utc).replace(second=0, microsecond=0)

    def send(seconds, event_type):
        event = {
            "event_id": str(uuid4()),
            "event_type": event_type,
            "event_time": None
            if seconds is None
            else (base + timedelta(seconds=seconds)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "received_at": base.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "duration_ms": None,
        }
        publish(producer, SOURCE, marker, json.dumps(event))

    def read(timeout, target):
        found = {TUMBLING: [], SLIDING: []}
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            record = consumer.poll(0.5)
            if record is None or record.error() or not record.value():
                continue
            data = json.loads(record.value())
            if target != marker and data.get("event_type") == marker:
                raise AssertionError("late event modified a closed window")
            if data.get("event_type") == target:
                found[record.topic()].append(data["events"])
            if len(found[TUMBLING]) >= 1 and len(found[SLIDING]) >= 2:
                return found
        return found

    consumer.subscribe([TUMBLING, SLIDING])
    try:
        send(None, marker)
        for seconds in (10, 20, 15):
            send(seconds, marker)
        send(150, "watermark-marker")
        initial = read(60, marker)
        assert initial == {TUMBLING: [3], SLIDING: [3, 3]}, initial
        send(12, marker)
        barrier = f"{marker}-barrier"
        send(200, barrier)
        send(330, "watermark-marker")
        # Both outputs must process past the late input and close a later window.
        assert read(60, barrier) == {TUMBLING: [1], SLIDING: [1, 1]}
        return {
            "within_watermark_events": 3,
            "tumbling_count": 3,
            "sliding_counts": [3, 3],
            "late_event_excluded": True,
        }
    finally:
        consumer.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--create-topics", action="store_true")
    args = parser.parse_args()
    if args.create_topics:
        create_topics()
    else:
        print(json.dumps(verify()))
