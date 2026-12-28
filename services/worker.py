import io
import logging
import os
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
DURATION = Histogram("hidden_inference_duration_seconds", "End-to-end worker inference duration")

def infer(event, client, model):
    started = time.perf_counter()
    try:
        response = client.get(f"/instances/{event.instance_id}/file")
        response.raise_for_status()
        ds = pydicom.dcmread(io.BytesIO(response.content))
        score, _ = infer_dataset(model, ds)
        return event.transition("inference.completed", score=score, model_version=MODEL_VERSION,
                                score_target=TARGET, duration_ms=(time.perf_counter()-started)*1000)
    except (ValueError, RuntimeError, httpx.HTTPError, NotImplementedError, AttributeError):
        logging.warning("Inference failed for correlation %s", event.correlation_id)
        return event.transition("inference.failed", error_code="inference_error", model_version=MODEL_VERSION,
                                score_target=TARGET, duration_ms=(time.perf_counter()-started)*1000)

def run():
    model = load_model(Path(os.getenv("MODEL_CACHE", "models/xrv")))
    start_http_server(int(os.getenv("INFERENCE_METRICS_PORT", "9101")), addr=os.getenv("METRICS_BIND", "127.0.0.1"))
    consumer = Consumer({"bootstrap.servers": KAFKA, "group.id": "hidden-inference-v1",
                         "enable.auto.commit": False, "auto.offset.reset": "earliest",
                         "max.poll.interval.ms": 300000})
    producer = Producer({"bootstrap.servers": KAFKA, "enable.idempotence": True})
    consumer.subscribe(["inference.requested"])
    try:
        with httpx.Client(base_url=ORTHANC, auth=ORTHANC_AUTH, timeout=30) as client:
            while True:
                message = consumer.poll(1)
                if message is None:
                    continue
                if message.error():
                    raise RuntimeError(str(message.error()))
                event = decode(message, producer)
                if event is not None:
                    result = infer(event, client, model)
                    publish(producer, result.event_type, str(result.correlation_id), result.model_dump_json())
                    COMPLETED.labels(result.event_type).inc()
                    DURATION.observe(result.duration_ms / 1000)
                consumer.commit(message=message, asynchronous=False)
    finally:
        consumer.close()

if __name__ == "__main__":
    run()
