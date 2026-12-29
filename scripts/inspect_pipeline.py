"""Capture a bounded Kafka snapshot with counts and consistency checks."""

import argparse
import json
import time
from uuid import uuid4

from confluent_kafka import Consumer, TopicPartition
from services.events import Event

TOPICS = [
    "study.received",
    "study.validated",
    "inference.requested",
    "inference.completed",
    "inference.failed",
]


def snapshot(bootstrap):
    consumer = Consumer(
        {
            "bootstrap.servers": bootstrap,
            "group.id": f"hidden-audit-{uuid4().hex}",
            "enable.auto.commit": False,
            "enable.partition.eof": True,
        }
    )
    records = {topic: [] for topic in TOPICS}
    assignments, ends = [], {}
    try:
        metadata = consumer.list_topics(timeout=10)
        for topic in TOPICS:
            for partition in metadata.topics[topic].partitions:
                key = (topic, partition)
                low, high = consumer.get_watermark_offsets(
                    TopicPartition(*key), timeout=5
                )
                if low < high:
                    ends[key] = high
                    assignments.append(TopicPartition(topic, partition, low))
        consumer.assign(assignments)
        deadline = time.perf_counter() + 30
        while ends and time.perf_counter() < deadline:
            message = consumer.poll(1)
            if message is None or message.error():
                continue
            key = (message.topic(), message.partition())
            if key not in ends:
                continue
            event = Event.model_validate_json(message.value())
            if (
                message.key() != str(event.correlation_id).encode()
                or event.event_type != message.topic()
            ):
                raise RuntimeError("partition key or event topic mismatch")
            records[message.topic()].append(event)
            if message.offset() + 1 >= ends[key]:
                del ends[key]
        if ends:
            raise TimeoutError("Kafka snapshot did not complete")
    finally:
        consumer.close()
    counts = {
        topic: {
            "records": len(events),
            "unique_events": len({e.event_id for e in events}),
            "unique_correlations": len({e.correlation_id for e in events}),
        }
        for topic, events in records.items()
    }
    received = {e.correlation_id for e in records["study.received"]}
    requested = {e.correlation_id for e in records["inference.requested"]}
    completed = {
        e.correlation_id
        for e in records["inference.completed"] + records["inference.failed"]
    }
    return {
        "topics": counts,
        "received_without_request": len(received - requested),
        "requested_without_result": len(requested - completed),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bootstrap", default="localhost:9092")
    print(json.dumps(snapshot(parser.parse_args().bootstrap), indent=2))
