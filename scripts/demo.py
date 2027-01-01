"""Manage an isolated synthetic-only Hidden Compose demonstration on Windows or Linux."""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from uuid import uuid4

import httpx
import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

ROOT = Path(__file__).resolve().parents[1]
API = "http://127.0.0.1:8000"
FLINK = "http://127.0.0.1:8081"
PROFILES = ("web", "archive", "inference", "lakehouse", "monitoring")


def wait_for(description, check, seconds=180):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        try:
            if check():
                print(f"{description}: ready", flush=True)
                return
        except (httpx.HTTPError, OSError, ValueError, BotoCoreError, ClientError):
            pass
        time.sleep(2)
    raise RuntimeError(f"Timed out waiting for {description}")


def get(url):
    response = httpx.get(url, timeout=35)
    response.raise_for_status()
    return response.json()


class Demo:
    def __init__(self, project, full):
        if not re.fullmatch(r"hidden-demo(?:-[a-z0-9][a-z0-9-]{0,30})?", project):
            raise ValueError(
                "Use a dedicated project name: hidden-demo or hidden-demo-<id>"
            )
        self.project = project
        self.full = full
        self.env = dict(
            os.environ,
            KAFKA_BOOTSTRAP="127.0.0.1:9092",
            ORTHANC_URL="http://127.0.0.1:8042",
            ORTHANC_USER="hidden",
            ORTHANC_PASSWORD="hidden-local",
            AWS_ACCESS_KEY_ID="hidden-dev",
            AWS_SECRET_ACCESS_KEY="hidden-local-test",
            IMAGE_ARCHIVE_ENDPOINT="http://127.0.0.1:8333",
            IMAGE_ARCHIVE_BUCKET="hidden-imaging",
            ICEBERG_S3_ENDPOINT="http://object-store:8333" if full else "",
            FLUSS_SQL_GATEWAY_URL="http://sql-gateway:8083" if full else "",
            FLUSS_BOOTSTRAP="coordinator-server:9123" if full else "",
        )
        self.prefix = [
            "docker",
            "compose",
            "--project-name",
            project,
            "-f",
            str(ROOT / "compose.yaml"),
        ]
        for profile in PROFILES:
            self.prefix += ["--profile", profile]

    def command(self, args, capture=False, timeout=600):
        return subprocess.run(
            args,
            cwd=ROOT,
            env=self.env,
            check=True,
            text=True,
            capture_output=capture,
            timeout=timeout,
        ).stdout

    def compose(self, *args, capture=False, timeout=600):
        return self.command(self.prefix + list(args), capture, timeout)

    def module(self, name, *args):
        self.command([sys.executable, "-m", name, *map(str, args)])

    def sql(self, path):
        target = "/tmp/hidden-demo-" + Path(path).name
        self.compose("cp", path, "jobmanager:" + target)
        result = self.compose(
            "exec",
            "-T",
            "jobmanager",
            "/opt/flink/bin/sql-client.sh",
            "-Dexecution.target=remote",
            "-Drest.address=jobmanager",
            "-f",
            target,
            capture=True,
            timeout=90,
        )
        print(result)
        if "Job ID:" not in result:
            raise RuntimeError(f"SQL did not submit a job: {path}")

    def start(self):
        # Never replay a persistent history into a new Flink job implicitly.
        existing = self.compose("ps", "-a", "-q", capture=True).strip()
        volumes = self.command(
            [
                "docker",
                "volume",
                "ls",
                "-q",
                "--filter",
                f"label=com.docker.compose.project={self.project}",
            ],
            capture=True,
        ).strip()
        if existing or volumes:
            raise RuntimeError(
                "This demo project already exists. Use check/run if running, or select a fresh project name after stopping it."
            )
        self.compose("config", "--quiet")
        self.compose(
            "up",
            "-d",
            "--build",
            "--wait",
            "--wait-timeout",
            "180",
            "kafka",
            "postgres",
            "orthanc",
            "jobmanager",
            "taskmanager",
            "api",
            "materializer",
            "object-store",
            "frontend",
        )
        wait_for(
            "Flink task manager", lambda: get(FLINK + "/overview")["taskmanagers"] >= 1
        )
        self.module("scripts.create_topics", "--bootstrap", "127.0.0.1:9092")
        self.sql("streaming/pipeline.sql")
        archive = boto3.client(
            "s3",
            endpoint_url=self.env["IMAGE_ARCHIVE_ENDPOINT"],
            aws_access_key_id=self.env["AWS_ACCESS_KEY_ID"],
            aws_secret_access_key=self.env["AWS_SECRET_ACCESS_KEY"],
            region_name="us-east-1",
            config=Config(
                connect_timeout=3,
                read_timeout=5,
                s3={"addressing_style": "path"},
                retries={"total_max_attempts": 1},
            ),
        )
        wait_for("archive", lambda: archive.list_buckets() is not None)
        existing_buckets = {
            bucket["Name"] for bucket in archive.list_buckets()["Buckets"]
        }
        for bucket in ("hidden-imaging", "hidden-history"):
            if bucket not in existing_buckets:
                archive.create_bucket(Bucket=bucket)
        if self.full:
            (ROOT / "models").mkdir(exist_ok=True)
            self.compose("build", "sql-gateway")
            self.compose("up", "-d", "zookeeper", "coordinator-server", "tablet-server")
            # Fluss starts asynchronously; retry the submission only when no job was accepted.
            for attempt in range(5):
                try:
                    self.sql("lakehouse/current-state.sql")
                    break
                except RuntimeError:
                    if attempt == 4:
                        raise
                    time.sleep(10)
            self.sql("lakehouse/iceberg-compose.sql")
            self.compose("up", "-d", "--no-deps", "--no-recreate", "sql-gateway")
            self.compose(
                "up",
                "-d",
                "--build",
                "inference",
                "metrics-exporter",
                "prometheus",
                "grafana",
            )
        self.check()

    def check(self):
        if not self.compose(
            "ps", "--status", "running", "-q", "api", capture=True
        ).strip():
            raise RuntimeError("The named demo project is not running.")
        wait_for("API database", lambda: get(API + "/health")["status"] == "ok")
        wait_for(
            "Flink jobs",
            lambda: any(
                job["state"] == "RUNNING"
                for job in get(FLINK + "/jobs/overview")["jobs"]
            ),
        )
        wait_for("React", lambda: get("http://127.0.0.1:8080/api/overview") is not None)
        if self.full:
            wait_for(
                "SQL Gateway", lambda: get("http://127.0.0.1:8083/v1/info") is not None
            )
            wait_for(
                "Prometheus",
                lambda: httpx.get("http://127.0.0.1:9090/-/ready").is_success,
            )
            wait_for(
                "Grafana",
                lambda: get("http://127.0.0.1:3000/api/health")["database"] == "ok",
            )
        print(json.dumps(get(API + "/api/overview")))

    def run(self):
        self.check()
        before = get(API + "/api/overview")
        expected = before["studies"] + 3
        directory = ROOT / "data" / "demo" / self.project / uuid4().hex
        self.module("scripts.synthetic_dicom", directory, "--count", 3)
        self.module("services.replay", directory, "--rate", 5)
        self.module("services.replay", directory, "--rate", 5)
        wait_for(
            "three new unique studies",
            lambda: get(API + "/api/overview")["studies"] == expected,
        )
        wait_for(
            "Flink requests",
            lambda: any(
                row["event_type"] == "inference.requested" and row["events"] == expected
                for row in get(API + "/api/streaming")
            ),
        )
        self.module("scripts.verify_archive")
        if self.full:
            wait_for(
                "real CPU inference",
                lambda: get(API + "/api/overview")["completed"] == expected
                and get(API + "/api/overview")["failed"] == 0,
                360,
            )
            correlation = get(API + "/api/studies?limit=1")[0]["payload"][
                "correlation_id"
            ]
            wait_for(
                "Fluss terminal result",
                lambda: (
                    get(API + "/api/live-state/" + correlation).get("state") or {}
                ).get("event_type")
                == "inference.completed",
            )
            wait_for(
                "Iceberg history",
                lambda: any(
                    table["records"] == expected
                    for table in get(API + "/api/history/storage").get("tables", [])
                ),
            )
        print(json.dumps(get(API + "/api/overview")))

    def recover(self):
        before = get(API + "/api/overview")
        self.compose("restart", "postgres")
        wait_for(
            "PostgreSQL projection recovery",
            lambda: all(
                get(API + "/api/overview")[key] == before[key]
                for key in ("studies", "completed", "failed")
            ),
        )
        if self.full:
            self.compose("restart", "object-store")
            wait_for(
                "Iceberg recovery",
                lambda: any(
                    table["records"] == before["completed"]
                    for table in get(API + "/api/history/storage").get("tables", [])
                ),
            )
            self.module("scripts.verify_archive")
        print("Projection and archived data remain available.")

    def stop(self):
        self.compose("stop", timeout=180)
        print("Stopped demo containers; named volumes retained.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("start", "check", "run", "recover", "stop"))
    parser.add_argument("--profile", choices=("light", "full"), default="light")
    parser.add_argument("--project", default="hidden-demo")
    args = parser.parse_args()
    demo = Demo(args.project, args.profile == "full")
    getattr(demo, args.action)()


if __name__ == "__main__":
    main()
