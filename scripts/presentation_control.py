"""Start/stop the verified local presentation process only (Windows and Linux)."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import time
from uuid import uuid4
import webbrowser

import httpx
import psutil

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / ".tools" / "presentation-runtime"


def load_record(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def owned(record):
    if not record:
        return None
    try:
        process = psutil.Process(record["pid"])
        args = process.cmdline()
        if (
            abs(process.create_time() - record["created"]) < 0.1
            and "services.presentation" in args
            and record["instance"] in args
        ):
            return process
    except (psutil.Error, KeyError, ValueError):
        pass
    return None


def health(port, instance):
    try:
        response = httpx.get(f"http://127.0.0.1:{port}/health", timeout=2)
        return (
            response.is_success
            and response.json().get("instance") == instance
            and response.json().get("mode") == "presentation"
        )
    except (httpx.HTTPError, ValueError):
        return False


def stop(path):
    record = load_record(path)
    process = owned(record)
    if process is None:
        print(
            "No verified Hidden presentation process is running. Nothing was stopped."
        )
        path.unlink(missing_ok=True)
        return
    # Capture descendants strictly from the verified server identity, never match names/ports.
    descendants = process.children(recursive=True)
    for child in reversed(descendants):
        try:
            child.terminate()
        except psutil.NoSuchProcess:
            pass
    try:
        process.terminate()
    except psutil.NoSuchProcess:
        pass
    _, alive = psutil.wait_procs(descendants + [process], timeout=8)
    for child in alive:
        try:
            child.kill()
        except psutil.NoSuchProcess:
            pass
    psutil.wait_procs(alive, timeout=4)
    path.unlink(missing_ok=True)
    print("Hidden presentation stopped. SQLite history and model cache retained.")


def start(path, port, no_browser):
    previous = load_record(path)
    process = owned(previous)
    url = f"http://127.0.0.1:{port}"
    if process and health(port, previous["instance"]):
        print(f"Hidden already running at {url}")
    elif process:
        raise SystemExit(
            "A Hidden presentation process is starting or unhealthy. Wait or stop it explicitly."
        )
    else:
        if not (ROOT / ".tools" / "presentation-ui" / "index.html").is_file():
            raise SystemExit("Dashboard build missing. Run Setup-Hidden.ps1 first.")
        if psutil.virtual_memory().available < 256 * 1024**2:
            raise SystemExit(
                "Insufficient available memory to start safely. Free at least 256 MiB first."
            )
        instance = uuid4().hex
        RUNTIME.mkdir(parents=True, exist_ok=True)
        log = RUNTIME / f"server-{port}.log"
        started = time.perf_counter()
        with log.open("w", encoding="utf-8") as output:
            child = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "services.presentation",
                    "--port",
                    str(port),
                    "--instance",
                    instance,
                ],
                cwd=ROOT,
                stdout=output,
                stderr=subprocess.STDOUT,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        try:
            process = psutil.Process(child.pid)
            path.write_text(
                json.dumps(
                    {
                        "pid": child.pid,
                        "created": process.create_time(),
                        "instance": instance,
                    }
                ),
                encoding="utf-8",
            )
        except psutil.Error:
            raise SystemExit(f"Hidden failed to start. See {log}")
        deadline = time.monotonic() + 45
        while time.monotonic() < deadline:
            if health(port, instance):
                print(
                    f"Hidden ready in {time.perf_counter() - started:.2f} seconds at {url}"
                )
                break
            if child.poll() is not None:
                path.unlink(missing_ok=True)
                raise SystemExit(
                    f"Hidden failed to start, possibly due to a port conflict or missing dependency. See {log}"
                )
            time.sleep(0.5)
        else:
            stop(path)
            raise SystemExit(f"Hidden startup timed out. See {log}")
    if not no_browser:
        webbrowser.open(url)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("start", "stop", "status"))
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    path = RUNTIME / f"server-{args.port}.json"
    if args.action == "start":
        start(path, args.port, args.no_browser)
    elif args.action == "stop":
        stop(path)
    else:
        record = load_record(path)
        print(
            "Running"
            if owned(record) and health(args.port, record["instance"])
            else "Not running"
        )


if __name__ == "__main__":
    main()
