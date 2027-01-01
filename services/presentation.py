"""Loopback-only presentation API; the distributed API remains a separate entry point."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager, closing
from datetime import datetime, timezone
import io
import json
from pathlib import Path
import re
import sqlite3
import statistics
import subprocess
import sys
import threading
import time
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware
import psutil

ROOT = Path(__file__).resolve().parents[1]
MAX_UPLOAD = 32 * 1024 * 1024
MIN_FREE_MIB = 768
WEIGHT_NAME = "nih-pc-chex-mimic_ch-google-openi-kaggle-densenet121-d121-tw-lr001-rot45-tr15-sc15-seed0-best.pt"


def now():
    return datetime.now(timezone.utc).isoformat()


class Store:
    def __init__(self, path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self.connect()) as db, db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS studies (
                    id TEXT PRIMARY KEY, source TEXT NOT NULL, modality TEXT NOT NULL,
                    status TEXT NOT NULL, created TEXT NOT NULL, updated TEXT NOT NULL,
                    score REAL, duration_ms REAL, model_version TEXT, score_target TEXT,
                    error_code TEXT, pipeline_ms REAL
                );
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY, study_id TEXT NOT NULL REFERENCES studies(id),
                    event_type TEXT NOT NULL, event_time TEXT NOT NULL, simulated INTEGER NOT NULL
                );
            """)
            for row in db.execute(
                "SELECT id FROM studies WHERE status NOT IN ('inference.completed','inference.failed')"
            ):
                self._event(db, row["id"], "inference.failed", False)
                db.execute(
                    "UPDATE studies SET status='inference.failed', updated=?, error_code='interrupted' WHERE id=?",
                    (now(), row["id"]),
                )

    def connect(self):
        db = sqlite3.connect(self.path, timeout=5)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        return db

    def query(self, sql, params=()):
        with closing(self.connect()) as db:
            return [dict(row) for row in db.execute(sql, params)]

    @staticmethod
    def _event(db, ident, stage, simulated):
        db.execute(
            "INSERT INTO events(study_id,event_type,event_time,simulated) VALUES(?,?,?,?)",
            (ident, stage, now(), int(simulated)),
        )

    def create(self, ident, source):
        timestamp = now()
        with closing(self.connect()) as db, db:
            db.execute(
                "INSERT INTO studies(id,source,modality,status,created,updated) VALUES(?,?,?,?,?,?)",
                (ident, source, "DX", "study.received", timestamp, timestamp),
            )
            self._event(db, ident, "study.received", False)
            self._event(db, ident, "kafka.accepted", True)
            self._event(db, ident, "study.validated", True)
            self._event(db, ident, "inference.requested", True)
            db.execute(
                "UPDATE studies SET status='inference.requested',updated=? WHERE id=?",
                (now(), ident),
            )

    def running(self, ident):
        with closing(self.connect()) as db, db:
            self._event(db, ident, "inference.running", False)
            db.execute(
                "UPDATE studies SET status='inference.running',updated=? WHERE id=?",
                (now(), ident),
            )

    def finish(self, ident, result, elapsed):
        failed = "error" in result
        status = "inference.failed" if failed else "inference.completed"
        with closing(self.connect()) as db, db:
            self._event(db, ident, status, False)
            self._event(db, ident, "fluss.updated", True)
            self._event(db, ident, "iceberg.recorded", True)
            db.execute(
                """UPDATE studies SET status=?,updated=?,score=?,duration_ms=?,model_version=?,score_target=?,error_code=?,pipeline_ms=?,modality=? WHERE id=?""",
                (
                    status,
                    now(),
                    result.get("score"),
                    result.get("duration_ms"),
                    result.get("model_version"),
                    result.get("score_target"),
                    result.get("error"),
                    elapsed,
                    result.get("modality", "DX"),
                    ident,
                ),
            )

    @staticmethod
    def payload(row):
        return {
            "study_id": row["id"],
            "correlation_id": row["id"],
            "source": row["source"],
            "modality": row["modality"],
            "event_type": row["status"],
            "event_time": row["updated"],
            "score": row["score"],
            "duration_ms": row["duration_ms"],
            "model_version": row["model_version"],
            "score_target": row["score_target"],
            "error_code": row["error_code"],
        }


class Presentation:
    def __init__(self, directory, sample_dir, model_dir, min_free_mib=MIN_FREE_MIB):
        self.directory = directory
        self.model_dir = model_dir
        self.store = Store(directory / "presentation.sqlite3")
        self.min_free_mib = min_free_mib
        self.executor = ThreadPoolExecutor(
            max_workers=1, thread_name_prefix="presentation"
        )
        self.lock = threading.Lock()
        self.active = None
        self.process = None
        self.closing = False
        # Clean only our own stranded temporary files after an interrupted session.
        for path in directory.iterdir():
            if path.is_file() and re.fullmatch(
                r"(?:upload-[a-f0-9]{32}\.(?:dcm|png|jpeg)|result-[a-f0-9]{32}\.json)",
                path.name,
            ):
                path.unlink(missing_ok=True)
        self.samples = {}
        from scripts.synthetic_dicom import create

        synthetic = directory / "fixtures"
        for i in range(1, 4):
            path = synthetic / f"synthetic-{i}.dcm"
            if not path.exists():
                create(path)
            self.samples[f"synthetic-{i}"] = (path, f"Synthetic fixture {i}")
        # Only the explicitly prepared local directory is exposed; names never enter the response.
        if sample_dir.is_dir():
            from services.dicom import inspect

            for i, path in enumerate(sorted(sample_dir.glob("*.dcm"))[:24], 1):
                try:
                    if (
                        path.is_symlink()
                        or path.resolve().parent != sample_dir.resolve()
                    ):
                        continue
                    inspect(path)
                except (ValueError, OSError):
                    continue
                self.samples[f"reviewed-{i}"] = (path, f"Reviewed local DICOM {i}")

    def close(self):
        with self.lock:
            self.closing = True
            process = self.process
            if process and process.poll() is None:
                self.stop_worker(process)
        self.executor.shutdown(wait=True)

    @staticmethod
    def stop_worker(process):
        try:
            descendants = psutil.Process(process.pid).children(recursive=True)
        except psutil.Error:
            descendants = []
        for child in reversed(descendants):
            try:
                child.terminate()
            except psutil.NoSuchProcess:
                pass
        if process.poll() is None:
            process.terminate()
        _, alive = psutil.wait_procs(descendants, timeout=4)
        for child in alive:
            try:
                child.kill()
            except psutil.NoSuchProcess:
                pass

    def submit(self, path, source, image_format, temporary=False):
        with self.lock:
            if self.closing:
                raise HTTPException(503, "Presentation is shutting down.")
            if self.active:
                raise HTTPException(
                    409, "An inference is already running. Wait for its result."
                )
            if not (self.model_dir / WEIGHT_NAME).is_file():
                raise HTTPException(
                    503,
                    "Model weights are missing. Run Setup-Hidden.bat or Setup-Hidden.ps1 first.",
                )
            available = psutil.virtual_memory().available // 1024**2
            if available < self.min_free_mib:
                raise HTTPException(
                    503,
                    f"Only {available} MiB RAM is available. Free at least {self.min_free_mib} MiB before inference.",
                )
            ident = uuid4().hex
            self.store.create(ident, source)
            self.active = ident
            self.executor.submit(self.execute, ident, path, image_format, temporary)
            return ident

    def execute(self, ident, path, image_format, temporary):
        started = time.perf_counter()
        output = self.directory / f"result-{ident}.json"
        result = {"error": "Local model worker failed. Check setup and available RAM."}
        try:
            self.store.running(ident)
            args = [
                sys.executable,
                "-m",
                "services.presentation_worker",
                "--model-dir",
                str(self.model_dir),
                "--input",
                str(path),
                "--format",
                image_format,
                "--output",
                str(output),
            ]
            with self.lock:
                if self.closing:
                    raise RuntimeError("Stopped before inference launched")
                self.process = subprocess.Popen(
                    args,
                    cwd=ROOT,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
                process = self.process
            try:
                process.wait(timeout=180)
            except subprocess.TimeoutExpired:
                self.stop_worker(process)
                process.wait()
                result = {"error": "Local inference timed out after 180 seconds."}
            if process.returncode == 0 and output.is_file():
                result = json.loads(output.read_text(encoding="utf-8"))
        except (OSError, ValueError, RuntimeError):
            pass
        finally:
            try:
                self.store.finish(ident, result, (time.perf_counter() - started) * 1000)
            finally:
                output.unlink(missing_ok=True)
                if temporary:
                    path.unlink(missing_ok=True)
                with self.lock:
                    self.process = None
                    self.active = None


def percentile(values, q):
    if not values:
        return None
    if len(values) == 1:
        return values[0]
    return statistics.quantiles(values, n=100, method="inclusive")[q - 1]


def create_app(
    directory=None,
    sample_dir=None,
    model_dir=None,
    frontend_dir=None,
    instance="local",
    min_free_mib=MIN_FREE_MIB,
):
    directory = Path(directory or ROOT / "data" / "presentation").resolve()
    sample_dir = Path(sample_dir or ROOT / "data" / "ricord-prepared").resolve()
    model_dir = Path(model_dir or ROOT / "models" / "xrv").resolve()
    presentation = Presentation(directory, sample_dir, model_dir, min_free_mib)
    store = presentation.store

    @asynccontextmanager
    async def lifespan(app):
        yield
        presentation.close()

    app = FastAPI(title="Hidden local presentation", lifespan=lifespan)
    app.add_middleware(
        TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"]
    )
    app.state.presentation = presentation

    @app.get("/health")
    def health():
        store.query("SELECT 1")
        return {"status": "ok", "mode": "presentation", "instance": instance}

    @app.get("/api/presentation/info")
    def info():
        return {
            "mode": "presentation",
            "active": presentation.active,
            "model_cached": (model_dir / WEIGHT_NAME).is_file(),
            "available_mib": psutil.virtual_memory().available // 1024**2,
            "min_free_mib": min_free_mib,
            "samples": [
                {"id": k, "label": v[1]} for k, v in presentation.samples.items()
            ],
        }

    @app.get("/api/presentation/preview/{sample_id}")
    def preview(sample_id: str):
        if sample_id not in presentation.samples:
            raise HTTPException(404, "Unknown sample")
        import numpy as np
        import pydicom
        from PIL import Image

        try:
            ds = pydicom.dcmread(presentation.samples[sample_id][0])
            if (
                int(ds.Rows) * int(ds.Columns) > 4096 * 4096
                or int(getattr(ds, "NumberOfFrames", 1)) != 1
            ):
                raise ValueError
            data = ds.pixel_array.astype(np.float32)
            if (
                data.ndim != 2
                or not np.isfinite(data).all()
                or data.max() == data.min()
            ):
                raise ValueError
            data = (data - data.min()) / (data.max() - data.min()) * 255
            if ds.PhotometricInterpretation == "MONOCHROME1":
                data = 255 - data
            image = Image.fromarray(data.astype(np.uint8))
            image.thumbnail((360, 360))
            buffer = io.BytesIO()
            image.save(buffer, format="PNG")
            return Response(
                buffer.getvalue(),
                media_type="image/png",
                headers={"Cache-Control": "no-store"},
            )
        except (ValueError, RuntimeError, OSError, AttributeError, NotImplementedError):
            raise HTTPException(422, "Sample preview unavailable")

    @app.post("/api/presentation/infer", status_code=202)
    async def infer(
        request: Request,
        sample_id: str | None = None,
        image_format: str = "dcm",
        approved: bool = False,
    ):
        # Custom header prevents cross-origin browser forms from submitting local work.
        if request.headers.get("X-Hidden-Presentation") != "local" or (
            request.headers.get("origin")
            and request.headers["origin"]
            not in (f"http://{request.headers.get('host')}",)
        ):
            raise HTTPException(
                403, "Only the local presentation dashboard can submit inference."
            )
        if sample_id:
            if sample_id not in presentation.samples:
                raise HTTPException(404, "Unknown sample")
            path, source = presentation.samples[sample_id]
            return {"id": presentation.submit(path, source, "dcm")}
        if not approved or image_format not in ("dcm", "png", "jpeg"):
            raise HTTPException(
                400,
                "Confirm the image is approved, de-identified and frontal; choose DICOM, PNG or JPEG.",
            )
        path = directory / f"upload-{uuid4().hex}.{image_format}"
        try:
            count = 0
            with path.open("xb") as stream:
                async for chunk in request.stream():
                    count += len(chunk)
                    if count > MAX_UPLOAD:
                        raise HTTPException(413, "Maximum input size is 32 MiB.")
                    stream.write(chunk)
            if not count:
                raise HTTPException(400, "No image was received.")
            return {
                "id": presentation.submit(
                    path, "Approved local upload", image_format, temporary=True
                )
            }
        except BaseException:
            path.unlink(missing_ok=True)
            raise

    @app.get("/api/presentation/events/{ident}")
    def events(ident: str):
        return store.query(
            "SELECT event_type,event_time,simulated FROM events WHERE study_id=? ORDER BY id",
            (ident,),
        )

    @app.get("/api/overview")
    def overview():
        row = store.query(
            "SELECT COUNT(*) AS studies, SUM(CASE WHEN status='inference.completed' THEN 1 ELSE 0 END) AS completed, SUM(CASE WHEN status='inference.failed' THEN 1 ELSE 0 END) AS failed FROM studies"
        )[0]
        return {
            **{k: v or 0 for k, v in row.items()},
            "events_last_minute": store.query(
                "SELECT COUNT(*) AS n FROM events WHERE julianday(event_time)>=julianday('now','-1 minute')"
            )[0]["n"],
        }

    @app.get("/api/studies")
    def studies():
        return [
            {"payload": store.payload(row)}
            for row in store.query(
                "SELECT * FROM studies ORDER BY updated DESC LIMIT 500"
            )
        ]

    @app.get("/api/inference")
    def inference():
        return [
            {"payload": store.payload(row)}
            for row in store.query(
                "SELECT * FROM studies WHERE status IN ('inference.completed','inference.failed') ORDER BY updated DESC LIMIT 500"
            )
        ]

    @app.get("/api/history")
    def history():
        return store.query(
            "SELECT strftime('%Y-%m-%dT%H:%M:00Z',event_time) AS bucket, COUNT(*) AS events, SUM(CASE WHEN event_type='inference.failed' THEN 1 ELSE 0 END) AS failed FROM events WHERE julianday(event_time)>=julianday('now','-1 day') GROUP BY bucket ORDER BY bucket"
        )

    @app.get("/api/streaming")
    def streaming():
        return store.query(
            "SELECT event_type, COUNT(*) AS events, MAX(event_time) AS latest, simulated FROM events GROUP BY event_type,simulated ORDER BY event_type"
        )

    @app.get("/api/infrastructure")
    def infrastructure():
        return [
            {"service": "FastAPI", "status": "Running locally"},
            {"service": "SQLite", "status": "Running locally"},
            {
                "service": "CPU inference",
                "status": "Processing" if presentation.active else "On demand",
            },
        ] + [
            {
                "service": name,
                "status": "Offline; simulated stage"
                if name in ("Kafka", "Flink", "Fluss", "Iceberg")
                else "Offline",
                "detail": "Full-stack measurements available under Recorded Evidence",
            }
            for name in (
                "Kafka",
                "Flink",
                "Fluss",
                "Iceberg",
                "Orthanc",
                "SeaweedFS",
                "Prometheus",
                "Grafana",
                "Kubernetes",
            )
        ]

    @app.get("/api/operations")
    def operations():
        rows = store.query(
            "SELECT duration_ms,pipeline_ms FROM studies WHERE status='inference.completed'"
        )
        values = [r["duration_ms"] for r in rows]
        return {
            "samples": len(values),
            "inference_p50_ms": percentile(values, 50),
            "inference_p95_ms": percentile(values, 95),
            "inference_p99_ms": percentile(values, 99),
            "pipeline_p95_ms": percentile([r["pipeline_ms"] for r in rows], 95),
            "consumer_lag": None,
        }

    @app.get("/api/history/storage")
    def history_storage():
        return {
            "status": "local",
            "tables": [
                {
                    "table": "SQLite studies",
                    "records": overview()["completed"],
                    "snapshot_count": 0,
                    "data_files": 0,
                }
            ],
        }

    @app.get("/api/live-state/{ident}")
    def live_state(ident: str):
        rows = store.query("SELECT * FROM studies WHERE id=?", (ident,))
        return {"status": "local", "state": store.payload(rows[0]) if rows else None}

    if frontend_dir:
        app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")
    return app


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--instance", default="local")
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data" / "presentation")
    parser.add_argument(
        "--sample-dir", type=Path, default=ROOT / "data" / "ricord-prepared"
    )
    parser.add_argument("--model-dir", type=Path, default=ROOT / "models" / "xrv")
    parser.add_argument(
        "--frontend-dir", type=Path, default=ROOT / ".tools" / "presentation-ui"
    )
    args = parser.parse_args()
    import uvicorn

    frontend = args.frontend_dir
    if not (frontend / "index.html").is_file():
        raise SystemExit("Dashboard build missing; run Setup-Hidden.ps1 first.")
    uvicorn.run(
        create_app(
            args.data_dir, args.sample_dir, args.model_dir, frontend, args.instance
        ),
        host="127.0.0.1",
        port=args.port,
        workers=1,
    )


if __name__ == "__main__":
    main()
