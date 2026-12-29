from contextlib import contextmanager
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
