"""Kafka delivery and safe dead-letter handling shared by consumer services."""

import hashlib
import json

from confluent_kafka import Producer
from pydantic import ValidationError
from prometheus_client import Counter

from services.events import Event

PUBLISHED = Counter(
    "hidden_kafka_published_total", "Acknowledged Kafka publications", ["topic"]
)

DEAD_LETTER_TOPIC = "pipeline.dead-letter"


def publish(producer: Producer, topic: str, key: str, payload: str):
    errors = []
    producer.produce(
        topic,
        key=key,
        value=payload,
        on_delivery=lambda error, _: errors.append(error) if error else None,
    )
    if producer.flush(30) or errors:
        raise RuntimeError(f"Kafka delivery failed for {topic}")
    PUBLISHED.labels(topic).inc()


def decode(message, producer, expected_type=None):
    """Report metadata-only poison records; never forward untrusted raw content."""
    try:
        event = Event.model_validate_json(message.value())
        if event.event_type != (expected_type or message.topic()):
            raise ValueError("topic mismatch")
        if message.key() != str(event.correlation_id).encode():
            raise ValueError("partition key mismatch")
        return event
    except (ValidationError, ValueError, TypeError):
        context = f"{message.topic()}:{message.partition()}:{message.offset()}"
        record = {
            "source_topic": message.topic(),
            "partition": message.partition(),
            "offset": message.offset(),
            "reason": "invalid_event",
            "payload_sha256": hashlib.sha256(message.value() or b"").hexdigest(),
        }
        publish(producer, DEAD_LETTER_TOPIC, context, json.dumps(record))
        return None
