"""Verify PostgreSQL policy insert/update propagate through actual Flink CDC join."""

import json
import time
from uuid import uuid4

import psycopg
from confluent_kafka import Consumer
from services.config import DATABASE, KAFKA


def await_policy(consumer, study_id, expected):
    start = time.perf_counter()
    while time.perf_counter() - start < 60:
        message = consumer.poll(1)
        if message is None or message.error() or not message.value():
            continue
        row = json.loads(message.value())
        if row.get("study_id") == study_id and row.get("policy_enabled") is expected:
            return (time.perf_counter() - start) * 1000
    raise TimeoutError(f"CDC policy value {expected} did not arrive")


def verify():
    consumer = Consumer(
        {
            "bootstrap.servers": KAFKA,
            "group.id": f"hidden-cdc-audit-{uuid4().hex}",
            "enable.auto.commit": False,
            "auto.offset.reset": "earliest",
        }
    )
    consumer.subscribe(["study.policy.enriched"])
    try:
        with psycopg.connect(DATABASE) as db:
            study = db.execute(
                "SELECT study_id FROM events e WHERE event_type='study.received' AND NOT EXISTS (SELECT 1 FROM study_policy p WHERE p.study_id=e.study_id) ORDER BY event_time LIMIT 1"
            ).fetchone()[0]
            db.execute(
                "INSERT INTO study_policy(study_id, enabled) VALUES (%s, FALSE) ON CONFLICT(study_id) DO UPDATE SET enabled=FALSE",
                (study,),
            )
            db.commit()
            first = await_policy(consumer, study, False)
            db.execute(
                "UPDATE study_policy SET enabled=TRUE WHERE study_id=%s", (study,)
            )
            db.commit()
            second = await_policy(consumer, study, True)
            return {
                "insert_false_observed": True,
                "update_true_observed": True,
                "first_observation_ms": first,
                "update_observation_ms": second,
            }
    finally:
        consumer.close()


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
