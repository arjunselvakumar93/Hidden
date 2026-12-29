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
