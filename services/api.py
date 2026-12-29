import time
import psycopg
from psycopg.rows import dict_row
from fastapi import FastAPI, Query
from prometheus_client import Counter, Histogram, make_asgi_app
from services.config import DATABASE
from services.telemetry import infrastructure

app = FastAPI(title="Hidden", version="0.1.0")
requests = Counter("hidden_api_requests_total", "Requests", ["status"])
latency = Histogram("hidden_api_request_seconds", "Request latency")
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
