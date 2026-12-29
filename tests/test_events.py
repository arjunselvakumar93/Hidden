from uuid import uuid4
import pytest
from pydantic import ValidationError
from services.events import Event, now


def event():
    return Event(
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


def test_round_trip():
    source = event()
    assert Event.model_validate_json(source.model_dump_json()) == source


def test_idempotent_result():
    source = event()
    assert (
        source.transition("inference.completed", model_version="v1").event_id
        == source.transition("inference.completed", model_version="v1").event_id
    )


def test_reject_invalid_modality():
    data = event().model_dump()
    data["modality"] = "MRI"
    with pytest.raises(ValidationError):
        Event.model_validate(data)
