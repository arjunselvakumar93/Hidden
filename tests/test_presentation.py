"""Presentation API contract and storage tests. Real model inference is tested separately."""

from pathlib import Path
import time

from fastapi.testclient import TestClient
from services.presentation import WEIGHT_NAME, Store, create_app


def test_local_store_persists_results_and_distinguishes_stages(tmp_path):
    path = tmp_path / "presentation.sqlite3"
    store = Store(path)
    store.create("test-study", "Synthetic fixture")
    store.running("test-study")
    store.finish(
        "test-study",
        {
            "score": 0.25,
            "duration_ms": 12.0,
            "model_version": "test-only",
            "score_target": "Pneumonia",
        },
        25.0,
    )
    reopened = Store(path)
    row = reopened.query("SELECT * FROM studies")[0]
    assert row["status"] == "inference.completed"
    assert row["score"] == 0.25
    events = {
        row["event_type"]: row["simulated"]
        for row in reopened.query("SELECT * FROM events")
    }
    assert events["kafka.accepted"] == 1
    assert events["fluss.updated"] == 1
    assert events["inference.completed"] == 0


def test_local_api_empty_and_safe_submission(tmp_path):
    app = create_app(tmp_path / "state", tmp_path / "samples", tmp_path / "models")
    with TestClient(app) as client:
        info = client.get("/api/presentation/info").json()
        assert info["mode"] == "presentation"
        assert len(info["samples"]) == 3
        assert client.get("/api/overview").json()["studies"] == 0
        assert any(
            "Offline" in row["status"]
            for row in client.get("/api/infrastructure").json()
            if row["service"] == "Kafka"
        )
        assert (
            client.post("/api/presentation/infer?sample_id=synthetic-1").status_code
            == 403
        )
        response = client.post(
            "/api/presentation/infer?sample_id=synthetic-1",
            headers={"X-Hidden-Presentation": "local"},
        )
        assert response.status_code == 503
        assert "weights" in response.json()["detail"]
        assert (
            client.post(
                "/api/presentation/infer?image_format=png",
                content=b"pixels",
                headers={"X-Hidden-Presentation": "local"},
            ).status_code
            == 400
        )
        response = client.post(
            "/api/presentation/infer?image_format=png&approved=true",
            content=b"pixels",
            headers={"X-Hidden-Presentation": "local"},
        )
        assert response.status_code == 503
        assert not list((tmp_path / "state").glob("upload-*"))


def test_local_worker_contract_and_repeat_submission(tmp_path, monkeypatch):
    models = tmp_path / "models"
    models.mkdir()
    (models / WEIGHT_NAME).touch()
    app = create_app(tmp_path / "state", tmp_path / "samples", models, min_free_mib=0)
    presentation = app.state.presentation

    # Unit-test the queue and database without invoking a model; CI/benchmark exercises real inference.
    def fake_execute(ident, path, image_format, temporary):
        presentation.store.running(ident)
        presentation.store.finish(
            ident,
            {
                "score": 0.25,
                "duration_ms": 9.0,
                "model_version": "test-only",
                "score_target": "Pneumonia",
            },
            20.0,
        )
        if temporary:
            Path(path).unlink(missing_ok=True)
        with presentation.lock:
            presentation.active = None

    monkeypatch.setattr(presentation, "execute", fake_execute)
    with TestClient(app) as client:
        for expected in (1, 2):
            response = client.post(
                "/api/presentation/infer?sample_id=synthetic-1",
                headers={"X-Hidden-Presentation": "local"},
            )
            assert response.status_code == 202
            ident = response.json()["id"]
            deadline = time.monotonic() + 5
            while time.monotonic() < deadline:
                if client.get("/api/presentation/info").json()["active"] is None:
                    break
                time.sleep(0.02)
            assert (
                client.get("/api/live-state/" + ident).json()["state"]["event_type"]
                == "inference.completed"
            )
            assert client.get("/api/overview").json()["completed"] == expected
        assert client.get("/api/history/storage").json()["tables"][0]["records"] == 2
        assert client.get("/api/operations").json()["samples"] == 2
        assert len(client.get("/api/inference").json()) == 2
