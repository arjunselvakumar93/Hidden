"""Bounded health checks against explicitly configured Hidden service endpoints."""

import os
import psycopg
from concurrent.futures import ThreadPoolExecutor

import httpx
from confluent_kafka.admin import AdminClient

from services.config import KAFKA, ORTHANC, ORTHANC_AUTH, DATABASE


def http_check(name, url, credentials=None):
    if not url:
        return {"service": name, "status": "unconfigured"}
    try:
        response = httpx.get(url, auth=credentials, timeout=2, follow_redirects=True)
        response.raise_for_status()
        return {"service": name, "status": "reachable"}
    except httpx.HTTPError:
        return {"service": name, "status": "unavailable"}


def kafka_check():
    try:
        metadata = AdminClient(
            {"bootstrap.servers": KAFKA, "socket.timeout.ms": 2000}
        ).list_topics(timeout=2)
        return {
            "service": "Kafka",
            "status": "reachable",
            "brokers": len(metadata.brokers),
        }
    except Exception:
        return {"service": "Kafka", "status": "unavailable"}


def iceberg_check():
    try:
        with psycopg.connect(DATABASE, connect_timeout=3) as db:
            catalog = db.execute("SELECT to_regclass('iceberg_tables')").fetchone()[0]
            if catalog is None:
                return {"service": "Iceberg", "status": "unconfigured"}
            count = db.execute(
                "SELECT count(*) FROM iceberg_tables WHERE table_namespace='hidden'"
            ).fetchone()[0]
        return {
            "service": "Iceberg",
            "status": "catalog reachable",
            "detail": f"{count} registered historical table(s)",
        }
    except psycopg.Error:
        return {"service": "Iceberg", "status": "unavailable"}


def flink_check():
    url = os.getenv("FLINK_REST_URL")
    if not url:
        return {"service": "Flink", "status": "unconfigured"}
    try:
        response = httpx.get(url.rstrip("/") + "/overview", timeout=2)
        response.raise_for_status()
        overview = response.json()
        return {
            "service": "Flink",
            "status": "reachable" if overview["taskmanagers"] > 0 else "degraded",
            "detail": f"{overview['jobs-running']} running job(s), {overview['taskmanagers']} TaskManager(s)",
        }
    except (httpx.HTTPError, KeyError, ValueError):
        return {"service": "Flink", "status": "unavailable"}


def infrastructure():
    checks = [
        lambda: kafka_check(),
        lambda: http_check("Orthanc", ORTHANC.rstrip("/") + "/system", ORTHANC_AUTH),
        flink_check,
        lambda: http_check(
            "Prometheus",
            os.getenv("PROMETHEUS_URL", "").rstrip("/") + "/-/ready"
            if os.getenv("PROMETHEUS_URL")
            else None,
        ),
        lambda: http_check(
            "Grafana",
            os.getenv("GRAFANA_URL", "").rstrip("/") + "/api/health"
            if os.getenv("GRAFANA_URL")
            else None,
        ),
        lambda: {"service": "Fluss", "status": "unconfigured"},
        iceberg_check,
        lambda: {"service": "Kubernetes", "status": "unconfigured"},
    ]
    with ThreadPoolExecutor(max_workers=5) as executor:
        return list(executor.map(lambda check: check(), checks))
