"""Send a deliberately malformed, nonmedical fixture and verify safe dead-letter routing."""

import hashlib
import json
import time
from uuid import uuid4

from confluent_kafka import Consumer, Producer
from services.config import KAFKA
from services.kafka_io import DEAD_LETTER_TOPIC, publish


def verify():
    payload = "synthetic malformed fixture " + uuid4().hex
    digest = hashlib.sha256(payload.encode()).hexdigest()
    consumer = Consumer(
        {
            "bootstrap.servers": KAFKA,
            "group.id": f"hidden-dlq-audit-{uuid4().hex}",
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
        }
    )
    producer = Producer({"bootstrap.servers": KAFKA, "enable.idempotence": True})
    consumer.subscribe([DEAD_LETTER_TOPIC])
    try:
        publish(producer, "study.received", "synthetic-invalid", payload)
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            record = consumer.poll(1)
            if record is None or record.error():
                continue
            data = json.loads(record.value())
            if data.get("payload_sha256") == digest:
                assert data["reason"] == "invalid_event"
                assert data["source_topic"] == "study.received"
                assert payload not in record.value().decode()
                return {"sanitized_dead_letter_observed": True}
        raise TimeoutError("dead-letter metadata not observed")
    finally:
        consumer.close()


if __name__ == "__main__":
    print(json.dumps(verify()))
