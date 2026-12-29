"""Measure API request latency separately from inference throughput."""

import argparse
import json
import platform
import statistics
import time
from urllib.request import urlopen


def run(url: str, count: int):
    samples = []
    started = time.monotonic()
    for _ in range(count):
        start = time.monotonic()
        with urlopen(url, timeout=10) as response:
            if response.status != 200:
                raise RuntimeError(response.status)
            response.read()
        samples.append((time.monotonic() - start) * 1000)
    elapsed = time.monotonic() - started
    quantiles = statistics.quantiles(samples, n=100, method="inclusive")
    return {
        "machine": platform.machine(),
        "platform": platform.platform(),
        "requests": count,
        "requests_per_second": count / elapsed,
        "p50_ms": statistics.median(samples),
        "p95_ms": quantiles[94],
        "p99_ms": quantiles[98],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://localhost:8000/api/overview")
    parser.add_argument("--count", type=int, default=100)
    args = parser.parse_args()
    if args.count < 2:
        parser.error("count must be at least two")
    print(json.dumps(run(args.url, args.count), indent=2))
