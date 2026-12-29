"""Measure real CPU forward-pass latency and research score distribution locally."""

import argparse
import json
from pathlib import Path
import statistics
from ml.xrv import MODEL_VERSION, TARGET, infer_file, load_model

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--model-cache", type=Path, default=Path("models/xrv"))
    args = parser.parse_args()
    model = load_model(args.model_cache)
    scores, timings = [], []
    failures = 0
    for path in sorted(args.directory.glob("*.dcm")):
        try:
            score, duration = infer_file(model, path)
            scores.append(score)
            timings.append(duration)
        except (ValueError, RuntimeError, NotImplementedError):
            failures += 1
    if not timings:
        raise RuntimeError("no medical images successfully processed")
    quantiles = (
        statistics.quantiles(timings, n=100, method="inclusive")
        if len(timings) > 1
        else timings * 99
    )
    print(
        json.dumps(
            {
                "model": MODEL_VERSION,
                "target": TARGET,
                "successes": len(scores),
                "failures": failures,
                "score_min": min(scores),
                "score_max": max(scores),
                "score_mean": statistics.mean(scores),
                "p50_ms": statistics.median(timings),
                "p95_ms": quantiles[94],
                "p99_ms": quantiles[98],
                "forward_pass_images_per_second": len(timings) / (sum(timings) / 1000),
            },
            indent=2,
        )
    )
