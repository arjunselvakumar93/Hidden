from contextlib import contextmanager
from unittest.mock import Mock
from uuid import uuid4

import psycopg
import pytest

from services import materializer
from services.events import Event, now


def received_event():
    return Event(
        event_id=uuid4(),
        correlation_id=uuid4(),
        trace_id=uuid4(),
        study_id="a" * 64,
        instance_id="b" * 40,
        modality="DX",
        event_type="study.received",
        event_time=now(),
        received_at=now(),
    )


class Database:
    def __init__(self, fail=False):
        self.closed = False
        self.fail = fail
        self.writes = []

    @contextmanager
    def transaction(self):
        if self.fail:
            raise psycopg.errors.AdminShutdown("test restart")
        yield

    def execute(self, query, values):
        assert "ON CONFLICT(event_id) DO NOTHING" in query
        self.writes.append(values)

    def close(self):
        self.closed = True


def test_projection_reconnects_and_persists_same_event(monkeypatch):
    original = Database(fail=True)
    replacement = Database()
    monkeypatch.setattr(
        materializer.psycopg, "connect", lambda *args, **kwargs: replacement
    )
    event = received_event()
    assert materializer.persist_event(original, event, retry_delay=0) is replacement
    assert original.closed
    assert replacement.writes[0][0] == event.event_id
    assert len(replacement.writes) == 1


def test_projection_surfaces_exhausted_retry(monkeypatch):
    failed = Database(fail=True)
    monkeypatch.setattr(materializer.psycopg, "connect", lambda *args, **kwargs: failed)
    with pytest.raises(psycopg.OperationalError):
        materializer.persist_event(
            None, received_event(), max_attempts=1, retry_delay=0
        )
    assert failed.closed


def test_kafka_offset_committed_only_after_projection(monkeypatch):
    message = Mock()
    message.error.return_value = None
    consumer = Mock()
    consumer.poll.side_effect = [message, RuntimeError("stop polling")]
    database = Database()
    operations = Mock()
    operations.persist.return_value = database
    consumer.commit = operations.commit
    monkeypatch.setattr(materializer, "Consumer", lambda config: consumer)
    monkeypatch.setattr(materializer, "Producer", lambda config: Mock())
    event = received_event()
    monkeypatch.setattr(materializer, "decode", lambda *args: event)
    monkeypatch.setattr(materializer, "persist_event", operations.persist)

    with pytest.raises(RuntimeError, match="stop polling"):
        materializer.run()

    assert [call[0] for call in operations.mock_calls] == ["persist", "commit"]
    operations.persist.assert_called_once_with(None, event)
    operations.commit.assert_called_once_with(message=message, asynchronous=False)
    assert database.closed
    consumer.close.assert_called_once()


def test_kafka_offset_remains_uncommitted_on_projection_failure(monkeypatch):
    message = Mock()
    message.error.return_value = None
    consumer = Mock()
    consumer.poll.return_value = message
    monkeypatch.setattr(materializer, "Consumer", lambda config: consumer)
    monkeypatch.setattr(materializer, "Producer", lambda config: Mock())
    monkeypatch.setattr(materializer, "decode", lambda *args: received_event())
    monkeypatch.setattr(
        materializer,
        "persist_event",
        Mock(side_effect=psycopg.OperationalError("database unavailable")),
    )

    with pytest.raises(psycopg.OperationalError, match="database unavailable"):
        materializer.run()

    consumer.commit.assert_not_called()
    consumer.close.assert_called_once()
