import httpx
from services.telemetry import http_check


def test_unconfigured_endpoint():
    assert http_check("Flink", None) == {"service": "Flink", "status": "unconfigured"}


def test_unreachable_endpoint(monkeypatch):
    def fail(*args, **kwargs):
        raise httpx.ConnectError("failed")

    monkeypatch.setattr(httpx, "get", fail)
    assert (
        http_check("Flink", "http://localhost:8081/overview")["status"] == "unavailable"
    )
