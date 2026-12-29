"""Bounded read-only Fluss point query through the supported Flink SQL Gateway REST API."""

import os
import logging
import re
import time
from urllib.parse import urlparse
from uuid import UUID

import httpx


def current_state(correlation: UUID):
    url = os.getenv("FLUSS_SQL_GATEWAY_URL")
    coordinator = os.getenv("FLUSS_BOOTSTRAP")
    rest = os.getenv("FLINK_REST_URL")
    if not url or not coordinator or not rest:
        return {"status": "unconfigured", "state": None}
    if not re.fullmatch(r"[A-Za-z0-9.-]+:[0-9]+", coordinator):
        return {"status": "unavailable", "state": None}
    address = urlparse(rest)
    with httpx.Client(
        base_url=url.rstrip("/"), timeout=httpx.Timeout(12, connect=3)
    ) as client:
        session_path = None
        try:
            response = client.post(
                "/v2/sessions",
                json={
                    "properties": {
                        "execution.target": "remote",
                        "rest.address": address.hostname,
                        "rest.port": str(address.port or 8081),
                        "execution.runtime-mode": "batch",
                        "parallelism.default": "1",
                    }
                },
            )
            response.raise_for_status()
            handle = response.json()["sessionHandle"]
            session_path = f"/v2/sessions/{handle}"
            response = client.post(
                session_path + "/configure-session",
                json={
                    "statement": f"CREATE CATALOG hidden_live WITH ('type'='fluss','bootstrap.servers'='{coordinator}')",
                    "executionTimeout": 0,
                },
            )
            response.raise_for_status()
            response = client.post(
                session_path + "/statements",
                json={
                    "statement": f"SELECT study_id, event_type, CAST(event_time AS STRING) AS event_time, model_version, score, score_target, duration_ms, retry_count, error_code FROM hidden_live.hidden.study_current WHERE correlation_id='{correlation}'",
                    "executionTimeout": 0,
                },
            )
            response.raise_for_status()
            result_path = (
                session_path
                + f"/operations/{response.json()['operationHandle']}/result/0"
            )
            deadline = time.monotonic() + 20
            while time.monotonic() < deadline:
                response = client.get(result_path, params={"rowFormat": "JSON"})
                response.raise_for_status()
                data = response.json()
                result = data.get("results") or {}
                rows = result.get("data") or []
                if rows:
                    columns = [column["name"] for column in result["columns"]]
                    return {
                        "status": "reachable",
                        "state": dict(zip(columns, rows[0]["fields"])),
                    }
                if data["resultType"] == "EOS":
                    return {"status": "reachable", "state": None}
                next_path = data.get("nextResultUri") or result_path
                if not next_path.startswith(session_path + "/operations/"):
                    raise ValueError("unexpected gateway result path")
                result_path = next_path
                time.sleep(0.25)
        except httpx.HTTPStatusError as exc:
            logging.warning(
                "Fluss SQL Gateway HTTP %s during %s",
                exc.response.status_code,
                exc.request.method,
            )
        except (httpx.HTTPError, KeyError, TypeError, ValueError) as exc:
            logging.warning("Fluss SQL Gateway read failed: %s", type(exc).__name__)
        finally:
            if session_path:
                try:
                    client.delete(session_path)
                except httpx.HTTPError:
                    pass
    return {"status": "unavailable", "state": None}
