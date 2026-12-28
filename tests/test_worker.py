from uuid import uuid4
import httpx
from services.events import Event, now
from services.worker import infer

def test_failed_inference_produces_versioned_result():
    source = Event(event_id=uuid4(), correlation_id=uuid4(), trace_id=uuid4(),
                   study_id="a"*64, instance_id="a"*40, event_type="inference.requested",
                   modality="CR", event_time=now(), received_at=now())
    with httpx.Client(base_url="http://orthanc.test", transport=httpx.MockTransport(
            lambda request: httpx.Response(404, request=request))) as client:
        failed = infer(source, client, None)
    assert failed.event_type == "inference.failed"
    assert failed.error_code == "inference_error"
    assert failed.correlation_id == source.correlation_id
    assert failed.duration_ms >= 0
    assert failed.model_version
