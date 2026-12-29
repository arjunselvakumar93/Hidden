"""Measure a new batch of synthetic DICOM fixtures through a running pipeline."""

import argparse
import json
from datetime import datetime
from pathlib import Path
import time

import httpx
import numpy as np

from scripts.synthetic_dicom import create
from services.replay import replay


def measure(directory: Path, count: int, endpoint: str, rate: float, timeout: int):
    if directory.exists():
        raise ValueError("choose a new synthetic benchmark directory")
    with httpx.Client(base_url=endpoint, timeout=10) as client:
        baseline = client.get("/api/overview")
        baseline.raise_for_status()
        original = baseline.json()
        before = client.get("/api/inference", params={"limit": 500})
        before.raise_for_status()
        previous = {row["payload"]["event_id"] for row in before.json()}
        for number in range(count):
            create(directory / f"synthetic-{number:04d}.dcm")
        started = time.perf_counter()
        replay(directory, rate, repeat=False)
        while time.perf_counter() - started < timeout:
            response = client.get("/api/overview")
            response.raise_for_status()
            current = response.json()
            if (
                current["completed"] + current["failed"]
                >= original["completed"] + original["failed"] + count
            ):
                break
            time.sleep(0.25)
        else:
            raise TimeoutError(
                f"synthetic inference benchmark did not complete: initial counts {original}, observed counts {current}"
            )
        elapsed = time.perf_counter() - started
        results = client.get("/api/inference", params={"limit": 500})
        results.raise_for_status()
        fresh = [
            row["payload"]
            for row in results.json()
            if row["payload"]["event_id"] not in previous
        ]
        if (
            len(fresh) != count
            or len({row["correlation_id"] for row in fresh}) != count
        ):
            raise RuntimeError("batch result count or correlation identity mismatch")
        completed = [row for row in fresh if row["event_type"] == "inference.completed"]
        if len(completed) != count:
            raise RuntimeError("synthetic inference failure")
        worker_ms = [row["duration_ms"] for row in completed]
        pipeline_ms = [
            1000
            * (
                datetime.fromisoformat(row["event_time"])
                - datetime.fromisoformat(row["received_at"])
            ).total_seconds()
            for row in completed
        ]
        return {
            "fixture_type": "synthetic DICOM",
            "count": count,
            "completed": len(completed),
            "failed": count - len(completed),
            "wall_seconds": round(elapsed, 3),
            "images_per_second": round(count / elapsed, 3),
            "inference_ms": {
                f"p{p}": round(float(np.percentile(worker_ms, p)), 2)
                for p in (50, 95, 99)
            },
            "pipeline_ms": {
                f"p{p}": round(float(np.percentile(pipeline_ms, p)), 2)
                for p in (50, 95, 99)
            },
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument(
        "--count", type=int, default=12, choices=range(1, 101), metavar="1-100"
    )
    parser.add_argument("--api", default="http://127.0.0.1:8000")
    parser.add_argument("--rate", type=float, default=100)
    parser.add_argument("--timeout", type=int, default=120)
    args = parser.parse_args()
    print(
        json.dumps(
            measure(args.directory, args.count, args.api, args.rate, args.timeout),
            indent=2,
        )
    )
