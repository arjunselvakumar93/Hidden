import json
from uuid import UUID

import httpx

from services import live_state


def test_read_only_fluss_gateway_v2(monkeypatch):
    monkeypatch.setenv("FLUSS_SQL_GATEWAY_URL", "http://gateway:8083")
    monkeypatch.setenv("FLUSS_BOOTSTRAP", "coordinator:9123")
    monkeypatch.setenv("FLINK_REST_URL", "http://jobmanager:8081")
    calls = []
    session = "/v2/sessions/test-session"
    operation = session + "/operations/test-operation/result/0"

    def reply(request):
        calls.append((request.method, request.url.path))
        if request.url.path == "/v2/sessions":
            return httpx.Response(200, json={"sessionHandle": "test-session"})
        if request.url.path == session + "/configure-session":
            assert b"CREATE CATALOG" in request.content
            assert json.loads(request.content)["executionTimeout"] == 0
            return httpx.Response(200, json={})
        if request.url.path == session + "/statements":
            assert b"SELECT study_id" in request.content
            assert json.loads(request.content)["executionTimeout"] == 0
            return httpx.Response(200, json={"operationHandle": "test-operation"})
        if request.url.path == operation:
            assert request.url.params["rowFormat"] == "JSON"
            return httpx.Response(
                200,
                json={
                    "resultType": "PAYLOAD",
                    "results": {
                        "columns": [{"name": "event_type"}],
                        "data": [{"fields": ["inference.completed"]}],
                    },
                },
            )
        if request.method == "DELETE" and request.url.path == session:
            return httpx.Response(200, json={})
        return httpx.Response(404)

    client = httpx.Client
    monkeypatch.setattr(
        live_state.httpx,
        "Client",
        lambda **kwargs: client(transport=httpx.MockTransport(reply), **kwargs),
    )
    result = live_state.current_state(UUID("7ccf53d9-8673-4f4b-9c52-41bf6c9b1299"))
    assert result == {
        "status": "reachable",
        "state": {"event_type": "inference.completed"},
    }
    assert calls[-1] == ("DELETE", session)
