"""Bounded health checks against explicitly configured Hidden service endpoints."""

import os
import socket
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


def fluss_check():
    endpoint = os.getenv("FLUSS_BOOTSTRAP")
    if not endpoint:
        return {"service": "Fluss", "status": "unconfigured"}
    try:
        host, port = endpoint.rsplit(":", 1)
        with socket.create_connection((host, int(port)), timeout=2):
            return {
                "service": "Fluss",
                "status": "reachable",
                "detail": "Coordinator RPC port reachable",
            }
    except (OSError, ValueError):
        return {"service": "Fluss", "status": "unavailable"}


def kubernetes_check():
    url = os.getenv("PROMETHEUS_URL")
    if not url:
        return {"service": "Kubernetes", "status": "unconfigured"}
    try:
        response = httpx.get(
            url.rstrip("/") + "/api/v1/query",
            params={
                "query": 'sum(kube_pod_status_ready{condition="true",namespace=~"hidden-.*"})'
            },
            timeout=2,
        )
        response.raise_for_status()
        rows = response.json()["data"]["result"]
        if not rows:
            return {"service": "Kubernetes", "status": "unconfigured"}
        return {
            "service": "Kubernetes",
            "status": "reachable",
            "detail": f"{int(float(rows[0]['value'][1]))} ready Hidden pods",
        }
    except (httpx.HTTPError, KeyError, ValueError, OverflowError):
        return {"service": "Kubernetes", "status": "unavailable"}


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
        fluss_check,
        iceberg_check,
        kubernetes_check,
    ]
    with ThreadPoolExecutor(max_workers=5) as executor:
        return list(executor.map(lambda check: check(), checks))
