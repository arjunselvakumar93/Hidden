import time
import os
from uuid import UUID
import httpx
from botocore.exceptions import BotoCoreError, ClientError
import psycopg
from psycopg.rows import dict_row
from fastapi import FastAPI, Query
from prometheus_client import Counter, Gauge, Histogram, make_asgi_app
from services.config import DATABASE
from services.telemetry import infrastructure
from services.history import inspect
from services.live_state import current_state

app = FastAPI(title="Hidden", version="0.1.0")
requests = Counter("hidden_api_requests_total", "Requests", ["status"])
latency = Histogram("hidden_api_request_seconds", "Request latency")
iceberg_snapshots = Gauge(
    "hidden_iceberg_snapshot_count",
    "Retained Iceberg snapshots from S3 metadata",
    ["table"],
)
iceberg_records = Gauge(
    "hidden_iceberg_record_count",
    "Current Iceberg historical records from S3 metadata",
    ["table"],
)
iceberg_metadata_available = Gauge(
    "hidden_iceberg_metadata_available", "Iceberg metadata read availability"
)
app.mount("/metrics", make_asgi_app())


@app.middleware("http")
async def measure(request, call_next):
    start = time.monotonic()
    response = await call_next(request)
    requests.labels(str(response.status_code)).inc()
    latency.observe(time.monotonic() - start)
    return response


def query(sql, params=()):
    with psycopg.connect(DATABASE, row_factory=dict_row, connect_timeout=5) as db:
        return db.execute(sql, params).fetchall()


@app.get("/health")
def health():
    query("SELECT 1")
    return {"status": "ok"}


@app.get("/api/overview")
def overview():
    return query("""SELECT count(DISTINCT study_id) FILTER (WHERE event_type='study.received') AS studies,
        count(*) FILTER (WHERE event_type='inference.completed') AS completed,
        count(*) FILTER (WHERE event_type IN ('study.rejected','inference.failed')) AS failed,
        count(*) FILTER (WHERE event_time >= now()-interval '1 minute') AS events_last_minute
        FROM events""")[0]


@app.get("/api/studies")
def studies(limit: int = Query(100, ge=1, le=500)):
    return query(
        """SELECT payload FROM (SELECT DISTINCT ON (correlation_id) payload, event_time FROM events
                    ORDER BY correlation_id, event_time DESC, event_id DESC) latest ORDER BY event_time DESC LIMIT %s""",
        (limit,),
    )


@app.get("/api/inference")
def inference(limit: int = Query(100, ge=1, le=500)):
    return query(
        """SELECT payload FROM events WHERE event_type IN ('inference.completed','inference.failed')
                    ORDER BY event_time DESC LIMIT %s""",
        (limit,),
    )


@app.get("/api/history")
def history():
    return query("""SELECT date_trunc('minute', event_time) AS bucket, count(*) AS events,
                    count(*) FILTER(WHERE event_type='inference.failed') AS failed
                    FROM events WHERE event_time >= now()-interval '24 hours'
                    GROUP BY 1 ORDER BY 1""")


@app.get("/api/streaming")
def streaming():
    return query(
        "SELECT event_type, count(*) AS events, max(event_time) AS latest FROM events GROUP BY event_type ORDER BY event_type"
    )


@app.get("/api/infrastructure")
def infrastructure_status():
    return infrastructure()


@app.get("/api/operations")
def operations():
    timing = query("""SELECT count(*) AS samples,
        percentile_cont(0.5) WITHIN GROUP (ORDER BY (payload->>'duration_ms')::float) AS inference_p50_ms,
        percentile_cont(0.95) WITHIN GROUP (ORDER BY (payload->>'duration_ms')::float) AS inference_p95_ms,
        percentile_cont(0.99) WITHIN GROUP (ORDER BY (payload->>'duration_ms')::float) AS inference_p99_ms,
        percentile_cont(0.95) WITHIN GROUP (ORDER BY extract(epoch FROM (event_time-(payload->>'received_at')::timestamptz))*1000) AS pipeline_p95_ms
        FROM events WHERE event_type='inference.completed' AND payload->>'duration_ms' IS NOT NULL""")[
        0
    ]
    lag = None
    prometheus = os.getenv("PROMETHEUS_URL")
    if prometheus:
        try:
            response = httpx.get(
                prometheus.rstrip("/") + "/api/v1/query",
                params={"query": "sum by (group) (hidden_kafka_consumer_lag)"},
                timeout=2,
            )
            response.raise_for_status()
            data = response.json()
            if data["status"] == "success" and data["data"]["result"]:
                lag = [
                    {
                        "group": row["metric"]["group"],
                        "lag": int(float(row["value"][1])),
                    }
                    for row in data["data"]["result"]
                ]
        except (httpx.HTTPError, KeyError, ValueError, OverflowError):
            pass
    return {**timing, "consumer_lag": lag}


@app.get("/api/history/storage")
def history_storage():
    endpoint = os.getenv("ICEBERG_S3_ENDPOINT")
    if not endpoint:
        iceberg_metadata_available.set(float("nan"))
        return {"status": "unconfigured", "tables": []}
    try:
        tables = []
        for table in inspect(endpoint):
            snapshot = next(
                (
                    row
                    for row in table["snapshots"]
                    if row["snapshot_id"] == table["current_snapshot"]
                ),
                {},
            )
            tables.append(
                {
                    "table": table["table"],
                    "snapshot_count": table["snapshot_count"],
                    "records": int(snapshot.get("total_records") or 0),
                    "data_files": int(snapshot.get("data_files") or 0),
                }
            )
        for table in tables:
            iceberg_snapshots.labels(table["table"]).set(table["snapshot_count"])
            iceberg_records.labels(table["table"]).set(table["records"])
        iceberg_metadata_available.set(1)
        return {"status": "reachable", "tables": tables}
    except (psycopg.Error, BotoCoreError, ClientError, KeyError, ValueError):
        iceberg_snapshots.clear()
        iceberg_records.clear()
        iceberg_metadata_available.set(0)
        return {"status": "unavailable", "tables": []}


@app.get("/api/live-state/{correlation_id}")
def live_state(correlation_id: UUID):
    return current_state(correlation_id)
