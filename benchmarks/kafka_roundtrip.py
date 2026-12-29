"""Measure real broker round trips on a dedicated, uniquely named topic."""

import argparse
import json
import statistics
import time
from uuid import uuid4

from confluent_kafka import Consumer, Producer
from confluent_kafka.admin import AdminClient, NewTopic

from services.events import Event, now
from services.kafka_io import publish


def run(bootstrap, count):
    topic = f"hidden.benchmark.{uuid4().hex}"
    admin = AdminClient({"bootstrap.servers": bootstrap})
    admin.create_topics(
        [
            NewTopic(
                topic,
                num_partitions=3,
                replication_factor=1,
                config={"retention.ms": "3600000"},
            )
        ]
    )[topic].result(20)
    producer = Producer({"bootstrap.servers": bootstrap, "enable.idempotence": True})
    consumer = Consumer(
        {
            "bootstrap.servers": bootstrap,
            "group.id": topic,
            "enable.auto.commit": False,
            "auto.offset.reset": "earliest",
        }
    )
    consumer.subscribe([topic])
    seen, timings = set(), []
    start = time.perf_counter()
    try:
        for index in range(count):
            correlation = uuid4()
            event = Event(
                event_id=uuid4(),
                correlation_id=correlation,
                trace_id=correlation,
                study_id="a" * 64,
                instance_id="a" * 40,
                event_type="study.received",
                modality="DX",
                event_time=now(),
                received_at=now(),
            )
            sent = time.perf_counter()
            publish(producer, topic, str(correlation), event.model_dump_json())
            deadline = time.perf_counter() + 15
            while time.perf_counter() < deadline:
                message = consumer.poll(0.5)
                if message is None:
                    continue
                if message.error():
                    raise RuntimeError(str(message.error()))
                actual = Event.model_validate_json(message.value())
                if (
                    actual.event_id != event.event_id
                    or message.key() != str(correlation).encode()
                ):
                    raise RuntimeError("unexpected record")
                if actual.event_id in seen:
                    raise RuntimeError("duplicate benchmark record")
                seen.add(actual.event_id)
                consumer.commit(message=message, asynchronous=False)
                timings.append((time.perf_counter() - sent) * 1000)
                break
            else:
                raise TimeoutError("broker event delivery timed out")
    finally:
        consumer.close()
    quantiles = statistics.quantiles(timings, n=100, method="inclusive")
    return {
        "scope": "Kafka synchronous publish/consume/commit roundtrip",
        "topic": topic,
        "sent": count,
        "received_unique": len(seen),
        "duplicates": 0,
        "missing": count - len(seen),
        "events_per_second": count / (time.perf_counter() - start),
        "p50_ms": statistics.median(timings),
        "p95_ms": quantiles[94],
        "p99_ms": quantiles[98],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bootstrap", default="localhost:9092")
    parser.add_argument("--count", type=int, default=100)
    args = parser.parse_args()
    if args.count < 2:
        parser.error("count must be at least 2")
    print(json.dumps(run(args.bootstrap, args.count), indent=2))
