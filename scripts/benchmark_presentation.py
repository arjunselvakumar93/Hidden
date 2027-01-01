"""Measure actual Windows/Linux presentation startup, process-tree RSS and CPU inference."""

import argparse
import json
from io import BytesIO
from pathlib import Path
import subprocess
import sys
import threading
import time
from uuid import uuid4

import httpx
import psutil
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8766)
    parser.add_argument(
        "--frontend-dir", type=Path, default=ROOT / ".tools" / "presentation-ui"
    )
    parser.add_argument("--output", type=Path)
    parser.add_argument("--synthetic-only", action="store_true")
    args = parser.parse_args()
    directory = ROOT / "data" / "presentation-benchmark" / uuid4().hex
    directory.mkdir(parents=True)
    url = f"http://127.0.0.1:{args.port}"
    instance = uuid4().hex
    baseline = psutil.virtual_memory().available / 1024**2
    started = time.perf_counter()
    with (directory / "server.log").open("w", encoding="utf-8") as log:
        child = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "services.presentation",
                "--port",
                str(args.port),
                "--instance",
                instance,
                "--data-dir",
                str(directory),
                "--frontend-dir",
                str(args.frontend_dir),
            ],
            cwd=ROOT,
            stdout=log,
            stderr=subprocess.STDOUT,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    process = psutil.Process(child.pid)
    peak = 0.0
    peak_workers = 0.0
    max_cpu = 0.0
    stop_event = threading.Event()

    def monitor():
        nonlocal peak, peak_workers, max_cpu
        known = {}
        while not stop_event.is_set():
            try:
                tree = [process, *process.children(recursive=True)]
                memory = 0
                workers = 0
                cpu = 0.0
                for item in tree:
                    try:
                        if item.pid not in known:
                            known[item.pid] = item
                            item.cpu_percent(None)
                        current = known[item.pid]
                        rss = current.memory_info().rss
                        memory += rss
                        if "services.presentation_worker" in current.cmdline():
                            workers += rss
                        cpu += current.cpu_percent(None)
                    except psutil.Error:
                        continue
                peak = max(peak, memory / 1024**2)
                peak_workers = max(peak_workers, workers / 1024**2)
                max_cpu = max(max_cpu, cpu)
            except psutil.Error:
                pass
            stop_event.wait(0.1)

    thread = threading.Thread(target=monitor, daemon=True)
    thread.start()
    try:
        with httpx.Client(base_url=url, timeout=10) as client:
            deadline = time.monotonic() + 45
            while time.monotonic() < deadline:
                try:
                    if client.get("/health").json().get("instance") == instance:
                        break
                except (httpx.HTTPError, ValueError):
                    pass
                if child.poll() is not None:
                    raise RuntimeError(
                        "Presentation API failed to start; inspect benchmark server.log"
                    )
                time.sleep(0.2)
            else:
                raise RuntimeError("Presentation startup timed out")
            startup = time.perf_counter() - started
            before = peak
            info = client.get("/api/presentation/info").json()
            samples = ["synthetic-1", "synthetic-1", "synthetic-raster"]
            if not args.synthetic_only and any(
                s["id"] == "reviewed-1" for s in info["samples"]
            ):
                samples.append("reviewed-1")
            results = []
            for sample in samples:
                request_started = time.perf_counter()
                headers = {"X-Hidden-Presentation": "local"}
                if sample == "synthetic-raster":
                    image = Image.frombytes("L", (64, 64), bytes(range(256)) * 16)
                    buffer = BytesIO()
                    image.save(buffer, format="PNG")
                    r = client.post(
                        "/api/presentation/infer",
                        params={"image_format": "png", "approved": "true"},
                        headers=headers,
                        content=buffer.getvalue(),
                    )
                else:
                    r = client.post(
                        "/api/presentation/infer",
                        params={"sample_id": sample},
                        headers=headers,
                    )
                r.raise_for_status()
                ident = r.json()["id"]
                deadline = time.monotonic() + 200
                while time.monotonic() < deadline:
                    state = client.get("/api/live-state/" + ident).json()["state"]
                    if state["event_type"] == "inference.failed":
                        raise RuntimeError(state["error_code"])
                    if state["event_type"] == "inference.completed":
                        break
                    time.sleep(0.3)
                else:
                    raise RuntimeError("Real inference timed out")
                row = {
                    "fixture": sample
                    if sample.startswith("synthetic")
                    else "reviewed_local_DICOM",
                    "forward_ms": state["duration_ms"],
                    "end_to_end_seconds": round(
                        time.perf_counter() - request_started, 3
                    ),
                    "model_version": state["model_version"],
                }
                if sample.startswith("synthetic"):
                    row["experimental_score"] = state["score"]
                results.append(row)
            overview = client.get("/api/overview").json()
            assert overview["completed"] == len(samples) and overview["failed"] == 0
            assert len(client.get("/api/inference").json()) == len(samples)
            # The worker exits between requests; the API does not keep Torch loaded.
            time.sleep(0.5)
            report = {
                "startup_seconds": round(startup, 3),
                "available_ram_before_mib": round(baseline, 1),
                "startup_peak_process_tree_rss_mib": round(before, 1),
                "peak_process_tree_rss_mib": round(peak, 1),
                "peak_inference_worker_rss_mib": round(peak_workers, 1),
                "peak_sampled_tree_cpu_percent": round(max_cpu, 1),
                "inference_threads": 2,
                "results": results,
                "overview": overview,
            }
            print(json.dumps(report, indent=2))
            if args.output:
                args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    finally:
        stop_event.set()
        thread.join()
        try:
            descendants = process.children(recursive=True)
        except psutil.Error:
            descendants = []
        for item in reversed(descendants):
            try:
                item.terminate()
            except psutil.Error:
                pass
        if child.poll() is None:
            child.terminate()
        _, alive = psutil.wait_procs(descendants, timeout=5)
        for item in alive:
            try:
                item.kill()
            except psutil.Error:
                pass
        try:
            child.wait(timeout=5)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()


if __name__ == "__main__":
    main()
