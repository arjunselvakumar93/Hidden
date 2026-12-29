"""Expose live Kafka consumer lag and Flink job/checkpoint telemetry."""

import os
import time
import logging

import httpx
from confluent_kafka import Consumer, ConsumerGroupTopicPartitions, TopicPartition
from confluent_kafka.admin import AdminClient
from prometheus_client import Gauge, start_http_server
from services.config import KAFKA

LAG = Gauge(
    "hidden_kafka_consumer_lag",
    "High watermark minus committed offset",
    ["group", "topic", "partition"],
)
FLINK_TASKMANAGERS = Gauge(
    "hidden_flink_taskmanagers", "Registered Flink task managers"
)
FLINK_SLOTS = Gauge("hidden_flink_slots_available", "Available Flink task slots")
CHECKPOINT_FAILURES = Gauge(
    "hidden_flink_checkpoints_failed", "Failed checkpoints", ["job"]
)
FLINK_RECORDS = Gauge(
    "hidden_flink_vertex_records",
    "Flink vertex records processed",
    ["job", "vertex", "direction"],
)
FLINK_RUNNING = Gauge("hidden_flink_jobs_running", "Running Flink jobs")
CHECKPOINTS = Gauge(
    "hidden_flink_checkpoints_completed", "Completed checkpoints", ["job"]
)
CHECKPOINT_DURATION = Gauge(
    "hidden_flink_checkpoint_duration_ms",
    "Latest completed checkpoint duration",
    ["job"],
)
SOURCE_UP = Gauge("hidden_metrics_source_up", "Metric source reachable", ["source"])
GROUPS = [
    "hidden-api-projection-v1",
    "hidden-inference-v1",
    "hidden-flink-v1",
    "hidden-policy-join-v1",
    "hidden-windows-v1",
]


def collect_kafka(admin, reader):
    LAG.clear()
    admin.list_topics(timeout=3)
    for group in GROUPS:
        try:
            result = admin.list_consumer_group_offsets(
                [ConsumerGroupTopicPartitions(group)]
            )[group].result(5)
            for offset in result.topic_partitions:
                if offset.offset < 0:
                    continue
                _, high = reader.get_watermark_offsets(
                    TopicPartition(offset.topic, offset.partition), timeout=3
                )
                LAG.labels(group, offset.topic, str(offset.partition)).set(
                    max(0, high - offset.offset)
                )
        except Exception:
            logging.warning("Could not read Kafka group %s", group)
    SOURCE_UP.labels("kafka").set(1)


def collect_flink(client):
    response = client.get("/jobs/overview")
    response.raise_for_status()
    jobs = [job for job in response.json()["jobs"] if job["state"] == "RUNNING"]
    overview = client.get("/overview")
    overview.raise_for_status()
    summary = overview.json()
    FLINK_TASKMANAGERS.set(summary["taskmanagers"])
    FLINK_SLOTS.set(summary["slots-available"])
    FLINK_RUNNING.set(len(jobs) if summary["taskmanagers"] else 0)
    CHECKPOINTS.clear()
    CHECKPOINT_DURATION.clear()
    CHECKPOINT_FAILURES.clear()
    FLINK_RECORDS.clear()
    for job in jobs:
        response = client.get(f"/jobs/{job['jid']}/checkpoints")
        response.raise_for_status()
        data = response.json()
        CHECKPOINTS.labels(job["jid"]).set(data["counts"]["completed"])
        CHECKPOINT_FAILURES.labels(job["jid"]).set(data["counts"]["failed"])
        detail = client.get(f"/jobs/{job['jid']}")
        detail.raise_for_status()
        for vertex in detail.json().get("vertices", []):
            metrics = vertex.get("metrics", {})
            for direction, field in (("in", "read-records"), ("out", "write-records")):
                if metrics.get(field, -1) >= 0:
                    FLINK_RECORDS.labels(job["jid"], vertex["id"], direction).set(
                        metrics[field]
                    )
        latest = data.get("latest", {}).get("completed")
        if latest:
            CHECKPOINT_DURATION.labels(job["jid"]).set(latest["end_to_end_duration"])
    SOURCE_UP.labels("flink").set(1)


def run():
    start_http_server(
        int(os.getenv("EXPORTER_PORT", "9102")),
        addr=os.getenv("METRICS_BIND", "127.0.0.1"),
    )
    admin = AdminClient({"bootstrap.servers": KAFKA, "socket.timeout.ms": 3000})
    reader = Consumer(
        {
            "bootstrap.servers": KAFKA,
            "group.id": "hidden-metrics-reader",
            "enable.auto.commit": False,
        }
    )
    try:
        with httpx.Client(
            base_url=os.getenv("FLINK_REST_URL", "http://localhost:8081"), timeout=3
        ) as client:
            while True:
                for name, collect in (
                    ("kafka", lambda: collect_kafka(admin, reader)),
                    ("flink", lambda: collect_flink(client)),
                ):
                    try:
                        collect()
                    except Exception:
                        SOURCE_UP.labels(name).set(0)
                        logging.warning("Metric source unavailable: %s", name)
                time.sleep(10)
    finally:
        reader.close()


if __name__ == "__main__":
    run()
