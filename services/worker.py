"""CPU inference consumer with bounded transient retries and graceful shutdown."""

import io
import logging
import os
import signal
import threading
import time
from pathlib import Path

import httpx
import pydicom
from confluent_kafka import Consumer, Producer
from prometheus_client import Counter, Histogram, start_http_server

from services.config import KAFKA, ORTHANC, ORTHANC_AUTH
from services.kafka_io import decode, publish
from ml.xrv import MODEL_VERSION, TARGET, infer_dataset, load_model

COMPLETED = Counter("hidden_inference_results_total", "Inference results", ["status"])
for status in ("inference.completed", "inference.failed"):
    COMPLETED.labels(status)
DURATION = Histogram(
    "hidden_inference_duration_seconds", "End-to-end worker inference duration"
)
RETRIES = Counter("hidden_inference_retries_total", "Transient inference fetch retries")
REQUESTS = Counter(
    "hidden_inference_requests_total", "Valid inference requests consumed"
)


def fetch_image(client, instance_id, max_attempts, retry_delay):
    for attempt in range(max_attempts):
        try:
            response = client.get(f"/instances/{instance_id}/file")
            response.raise_for_status()
            return response.content, attempt
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code < 500 or attempt + 1 == max_attempts:
                return None, attempt
        except httpx.TransportError:
            if attempt + 1 == max_attempts:
                return None, attempt
        RETRIES.inc()
        time.sleep(retry_delay * (2**attempt))


def infer(event, client, model, max_attempts=3, retry_delay=0.25):
    started = time.perf_counter()
    retry_count = 0
    try:
        content, retry_count = fetch_image(
            client, event.instance_id, max_attempts, retry_delay
        )
        if content is None:
            raise RuntimeError("image unavailable")
        ds = pydicom.dcmread(io.BytesIO(content))
        score, _ = infer_dataset(model, ds)
        return event.transition(
            "inference.completed",
            score=score,
            model_version=MODEL_VERSION,
            score_target=TARGET,
            retry_count=retry_count,
            duration_ms=(time.perf_counter() - started) * 1000,
        )
    except (
        ValueError,
        pydicom.errors.InvalidDicomError,
        RuntimeError,
        httpx.HTTPError,
        NotImplementedError,
        AttributeError,
    ):
        logging.warning("Inference failed for correlation %s", event.correlation_id)
        return event.transition(
            "inference.failed",
            error_code="inference_error",
            model_version=MODEL_VERSION,
            score_target=TARGET,
            retry_count=retry_count,
            duration_ms=(time.perf_counter() - started) * 1000,
        )


def run():
    model = load_model(Path(os.getenv("MODEL_CACHE", "models/xrv")))
    start_http_server(
        int(os.getenv("INFERENCE_METRICS_PORT", "9101")),
        addr=os.getenv("METRICS_BIND", "127.0.0.1"),
    )
    stop = threading.Event()
    signal.signal(signal.SIGINT, lambda *_: stop.set())
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    group = os.getenv("INFERENCE_GROUP_ID", "hidden-inference-v1")
    requests = os.getenv("INFERENCE_REQUEST_TOPIC", "inference.requested")
    completed = os.getenv("INFERENCE_COMPLETED_TOPIC", "inference.completed")
    failed = os.getenv("INFERENCE_FAILED_TOPIC", "inference.failed")
    consumer = Consumer(
        {
            "bootstrap.servers": KAFKA,
            "group.id": group,
            "enable.auto.commit": False,
            "auto.offset.reset": "earliest",
            "max.poll.interval.ms": 300000,
        }
    )
    producer = Producer({"bootstrap.servers": KAFKA, "enable.idempotence": True})
    consumer.subscribe([requests])
    try:
        with httpx.Client(base_url=ORTHANC, auth=ORTHANC_AUTH, timeout=30) as client:
            while not stop.is_set():
                message = consumer.poll(1)
                if message is None:
                    continue
                if message.error():
                    raise RuntimeError(str(message.error()))
                event = decode(message, producer, expected_type="inference.requested")
                if event is not None:
                    REQUESTS.inc()
                    result = infer(event, client, model)
                    topic = (
                        completed
                        if result.event_type == "inference.completed"
                        else failed
                    )
                    publish(
                        producer,
                        topic,
                        str(result.correlation_id),
                        result.model_dump_json(),
                    )
                    COMPLETED.labels(result.event_type).inc()
                    DURATION.observe(result.duration_ms / 1000)
                consumer.commit(message=message, asynchronous=False)
    finally:
        consumer.close()


if __name__ == "__main__":
    run()
