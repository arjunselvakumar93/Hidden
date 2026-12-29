import logging
import time

import psycopg
from confluent_kafka import Consumer, Producer

from services.config import DATABASE, KAFKA
from services.events import TOPICS
from services.kafka_io import decode


def persist_event(db, event, max_attempts=5, retry_delay=0.5):
    """Reconnect on transient database failure without acknowledging the Kafka input."""
    for attempt in range(max_attempts):
        try:
            if db is None or db.closed:
                db = psycopg.connect(DATABASE, connect_timeout=5)
            with db.transaction():
                db.execute(
                    """INSERT INTO events(event_id, study_id, correlation_id, event_type, event_time, payload)
                       VALUES (%s,%s,%s,%s,%s,%s::jsonb) ON CONFLICT(event_id) DO NOTHING""",
                    (
                        event.event_id,
                        event.study_id,
                        event.correlation_id,
                        event.event_type,
                        event.event_time,
                        event.model_dump_json(),
                    ),
                )
            return db
        except (psycopg.OperationalError, psycopg.InterfaceError):
            if db is not None:
                db.close()
                db = None
            if attempt + 1 == max_attempts:
                raise
            logging.warning(
                "Projection database unavailable; retrying uncommitted event"
            )
            time.sleep(retry_delay * (2**attempt))


def run():
    consumer = Consumer(
        {
            "bootstrap.servers": KAFKA,
            "group.id": "hidden-api-projection-v1",
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
        }
    )
    producer = Producer({"bootstrap.servers": KAFKA, "enable.idempotence": True})
    consumer.subscribe(TOPICS)
    db = None
    try:
        while True:
            message = consumer.poll(1)
            if message is None:
                continue
            if message.error():
                raise RuntimeError(str(message.error()))
            event = decode(message, producer)
            if event is not None:
                db = persist_event(db, event)
            consumer.commit(message=message, asynchronous=False)
    finally:
        if db is not None:
            db.close()
        consumer.close()


if __name__ == "__main__":
    run()
