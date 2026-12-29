"""Verify distinct lifecycle rows streamed from Fluss to the audit Kafka topic."""

import argparse
import json
from collections import Counter
import time
from uuid import uuid4

from confluent_kafka import Consumer
from services.config import KAFKA


def verify(expected):
    consumer = Consumer(
        {
            "bootstrap.servers": KAFKA,
            "group.id": f"hidden-fluss-log-audit-{uuid4().hex}",
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
        }
    )
    consumer.subscribe(["pipeline.fluss.audit"])
    observed = {}
    count = 0
    deadline = time.monotonic() + 60
    try:
        while time.monotonic() < deadline and count < 4 * expected:
            message = consumer.poll(1)
            if message is None or message.error() or not message.value():
                continue
            row = json.loads(message.value())
            count += 1
            observed[row["event_id"]] = (row["correlation_id"], row["event_type"])
        phases = Counter(phase for _, phase in observed.values())
        expected_phases = {
            phase: expected
            for phase in (
                "study.received",
                "study.validated",
                "inference.requested",
                "inference.completed",
            )
        }
        if (
            count != len(observed)
            or phases != expected_phases
            or len({correlation for correlation, _ in observed.values()}) != expected
        ):
            raise RuntimeError(
                "Fluss lifecycle count, event identity or correlation inconsistency"
            )
        return {
            "unique_events": len(observed),
            "unique_correlations": expected,
            "phases": phases,
        }
    finally:
        consumer.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected", type=int, required=True)
    print(json.dumps(verify(parser.parse_args().expected)))
