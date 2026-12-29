import psycopg
from confluent_kafka import Consumer, Producer

from services.config import DATABASE, KAFKA
from services.events import TOPICS
from services.kafka_io import decode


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
    try:
        with psycopg.connect(DATABASE, connect_timeout=5) as db:
            while True:
                message = consumer.poll(1)
                if message is None:
                    continue
                if message.error():
                    raise RuntimeError(str(message.error()))
                event = decode(message, producer)
                if event is not None:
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
                consumer.commit(message=message, asynchronous=False)
    finally:
        consumer.close()


if __name__ == "__main__":
    run()
