from fastapi.testclient import TestClient
from services import api


def test_overview_uses_projection(monkeypatch):
    expected = {"studies": 8, "completed": 5, "failed": 1, "events_last_minute": 4}
    monkeypatch.setattr(api, "query", lambda _: [expected])
    with TestClient(api.app) as client:
        assert client.get("/api/overview").json() == expected


def test_limit_validation():
    with TestClient(api.app) as client:
        assert client.get("/api/studies?limit=501").status_code == 422


def test_health_uses_database(monkeypatch):
    monkeypatch.setattr(api, "query", lambda _: [{"?column?": 1}])
    with TestClient(api.app) as client:
        assert client.get("/health").json() == {"status": "ok"}


def test_operations_reports_unavailable_lag(monkeypatch):
    monkeypatch.delenv("PROMETHEUS_URL", raising=False)
    expected = {
        "samples": 3,
        "inference_p50_ms": 10.0,
        "inference_p95_ms": 20.0,
        "inference_p99_ms": 25.0,
        "pipeline_p95_ms": 90.0,
    }
    monkeypatch.setattr(api, "query", lambda _: [expected])
    with TestClient(api.app) as client:
        response = client.get("/api/operations")
        assert response.json() == {**expected, "consumer_lag": None}
