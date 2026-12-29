"""Microbenchmark Pydantic event decoding; excludes all network and model latency."""

import argparse
import json
import platform
import statistics
import time
from uuid import uuid4

from services.events import Event, now


def run(count: int):
    sample = Event(
        event_id=uuid4(),
        correlation_id=uuid4(),
        trace_id=uuid4(),
        study_id="a" * 64,
        instance_id="a" * 40,
        event_type="study.received",
        modality="DX",
        event_time=now(),
        received_at=now(),
    ).model_dump_json()
    samples = []
    start = time.perf_counter()
    for _ in range(count):
        individual = time.perf_counter_ns()
        Event.model_validate_json(sample)
        samples.append((time.perf_counter_ns() - individual) / 1000)
    elapsed = time.perf_counter() - start
    quantiles = statistics.quantiles(samples, n=100, method="inclusive")
    return {
        "scope": "local event schema decoding only",
        "platform": platform.platform(),
        "python": platform.python_version(),
        "count": count,
        "events_per_second": count / elapsed,
        "p50_us": statistics.median(samples),
        "p95_us": quantiles[94],
        "p99_us": quantiles[98],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=10000)
    args = parser.parse_args()
    if args.count < 2:
        parser.error("count must be at least two")
    print(json.dumps(run(args.count), indent=2))
