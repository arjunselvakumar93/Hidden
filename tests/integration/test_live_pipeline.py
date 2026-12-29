"""Tests against an explicitly selected running Hidden environment."""

import os
import httpx
import pytest
import psycopg

from scripts.inspect_pipeline import snapshot

pytestmark = pytest.mark.skipif(
    os.getenv("HIDDEN_LIVE_TESTS") != "1",
    reason="requires explicitly selected running Hidden services",
)


def test_live_pipeline_has_no_missing_correlations():
    observed = snapshot(os.environ["KAFKA_BOOTSTRAP"])
    received = observed["topics"]["study.received"]["unique_correlations"]
    assert received > 0
    assert observed["received_without_request"] == 0
    assert observed["requested_without_result"] == 0
    assert observed["topics"]["inference.completed"]["unique_correlations"] == received


def test_database_projection_matches_api():
    with psycopg.connect(os.environ["DATABASE_URL"]) as connection:
        count = connection.execute(
            "SELECT COUNT(DISTINCT study_id) FROM events WHERE event_type='study.received'"
        ).fetchone()[0]
        results = connection.execute(
            "SELECT COUNT(*) FROM events WHERE event_type='inference.completed'"
        ).fetchone()[0]
    response = httpx.get(os.environ["HIDDEN_API_URL"] + "/api/overview", timeout=10)
    response.raise_for_status()
    assert response.json()["studies"] == count
    assert response.json()["completed"] == results


def test_actual_flink_state_and_checkpoints():
    response = httpx.get(os.environ["FLINK_REST_URL"] + "/jobs/overview", timeout=10)
    response.raise_for_status()
    running = [job for job in response.json()["jobs"] if job["state"] == "RUNNING"]
    assert running
    pipeline = next(job for job in running if "requested" in job["name"])
    checkpoints = httpx.get(
        os.environ["FLINK_REST_URL"] + f"/jobs/{pipeline['jid']}/checkpoints",
        timeout=10,
    ).json()
    assert checkpoints["counts"]["completed"] > 0
