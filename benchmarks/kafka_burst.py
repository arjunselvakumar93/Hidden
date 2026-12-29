"""Measure broker-backed metadata burst throughput and acknowledgement/consume latency."""

import argparse
import json
import statistics
import time
from uuid import uuid4

import psutil
from confluent_kafka import Consumer, Producer
from confluent_kafka.admin import AdminClient, NewTopic

from services.events import Event, now


def run(bootstrap: str, count: int, broker_pid: int | None):
    topic = f"hidden.burst.{uuid4().hex}"
    admin = AdminClient({"bootstrap.servers": bootstrap})
    admin.create_topics(
        [
            NewTopic(
                topic,
                num_partitions=3,
                replication_factor=1,
                config={"retention.ms": "604800000"},
            )
        ]
    )[topic].result(20)
    producer = Producer(
        {
            "bootstrap.servers": bootstrap,
            "enable.idempotence": True,
            "linger.ms": 5,
        }
    )
    consumer = Consumer(
        {
            "bootstrap.servers": bootstrap,
            "group.id": topic,
            "enable.auto.commit": False,
            "auto.offset.reset": "earliest",
        }
    )
    consumer.subscribe([topic])
    broker = psutil.Process(broker_pid) if broker_pid else None
    if broker:
        broker.cpu_percent(None)
    started = time.perf_counter()
    pending, timings, errors, partitions = {}, [], [], {}
    duplicates = 0

    def delivery(error, _):
        if error:
            errors.append(str(error))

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
            pending[event.event_id] = time.perf_counter()
            while True:
                try:
                    producer.produce(
                        topic,
                        key=str(correlation),
                        value=event.model_dump_json(),
                        on_delivery=delivery,
                    )
                    break
                except BufferError:
                    producer.poll(0.1)
            producer.poll(0)
        if producer.flush(60) or errors:
            raise RuntimeError("Broker did not acknowledge the full workload")
        produced = time.perf_counter()
        deadline = time.perf_counter() + 120
        while pending and time.perf_counter() < deadline:
            message = consumer.poll(0.5)
            if message is None or message.error():
                continue
            event = Event.model_validate_json(message.value())
            if message.key() != str(event.correlation_id).encode():
                raise RuntimeError("Partition key mismatch")
            timestamp = pending.pop(event.event_id, None)
            if timestamp is None:
                duplicates += 1
                continue
            timings.append((time.perf_counter() - timestamp) * 1000)
            partitions[message.partition()] = partitions.get(message.partition(), 0) + 1
        commits = consumer.commit(asynchronous=False)
        lag = sum(
            max(0, consumer.get_watermark_offsets(offset, timeout=5)[1] - offset.offset)
            for offset in commits
        )
        elapsed = time.perf_counter() - started
    finally:
        consumer.close()
    if pending:
        raise TimeoutError(f"{len(pending)} metadata events missing")
    quantiles = statistics.quantiles(timings, n=100, method="inclusive")
    return {
        "scope": "Kafka burst publish/acknowledge/consume/batch-commit; metadata only",
        "sent": count,
        "received": len(timings),
        "duplicates": duplicates,
        "missing": len(pending),
        "publish_events_per_sec": count / (produced - started),
        "roundtrip_events_per_sec": count / elapsed,
        "p50_ms": statistics.median(timings),
        "p95_ms": quantiles[94],
        "p99_ms": quantiles[98],
        "partition_counts": partitions,
        "consumer_lag_after_commit": lag,
        "broker_rss_mib_end": round(broker.memory_info().rss / (1024**2), 1)
        if broker
        else None,
        "broker_cpu_percent_interval": broker.cpu_percent(None) if broker else None,
        "system_memory_percent_end": psutil.virtual_memory().percent,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bootstrap", default="localhost:9092")
    parser.add_argument("--count", type=int, default=1000)
    parser.add_argument("--broker-pid", type=int)
    args = parser.parse_args()
    if args.count < 2:
        parser.error("count must be at least two")
    print(json.dumps(run(args.bootstrap, args.count, args.broker_pid), indent=2))
