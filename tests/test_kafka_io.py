import json
from uuid import uuid4

import pytest

from services.events import Event, now
from services.kafka_io import decode, publish, DEAD_LETTER_TOPIC


class Producer:
    def __init__(self):
        self.sent = []
        self.pending = 0

    def produce(self, topic, key, value, on_delivery):
        self.sent.append((topic, key, value))
        on_delivery(None, None)

    def flush(self, timeout):
        return self.pending


class Message:
    def __init__(self, value, key=b"bad", topic="study.received"):
        self._value = value
        self._key = key
        self._topic = topic

    def value(self):
        return self._value

    def key(self):
        return self._key

    def topic(self):
        return self._topic

    def partition(self):
        return 0

    def offset(self):
        return 9


def test_poison_message_is_redacted():
    producer = Producer()
    assert decode(Message(b"untrusted-patient-data"), producer) is None
    topic, key, value = producer.sent[0]
    assert topic == DEAD_LETTER_TOPIC
    assert key == "study.received:0:9"
    assert "untrusted-patient-data" not in value
    assert json.loads(value)["reason"] == "invalid_event"


def test_valid_key_and_topic_pass():
    source = Event(
        event_id=uuid4(),
        correlation_id=uuid4(),
        trace_id=uuid4(),
        study_id="a" * 64,
        instance_id="a" * 40,
        event_type="study.received",
        modality="DX",
        event_time=now(),
        received_at=now(),
    )
    producer = Producer()
    assert (
        decode(
            Message(
                source.model_dump_json().encode(), str(source.correlation_id).encode()
            ),
            producer,
        )
        == source
    )
    assert not producer.sent
    assert decode(Message(source.model_dump_json().encode()), producer) is None


def test_delivery_failure_is_raised():
    producer = Producer()
    producer.pending = 1
    with pytest.raises(RuntimeError):
        publish(producer, "study.received", "key", "{}")
