import psycopg
from confluent_kafka import Consumer
from services.config import DATABASE, KAFKA
from services.events import Event, TOPICS

def run():
    consumer = Consumer({"bootstrap.servers": KAFKA, "group.id": "hidden-api-projection-v1",
                         "auto.offset.reset": "earliest", "enable.auto.commit": False})
    consumer.subscribe(TOPICS)
    try:
        with psycopg.connect(DATABASE) as db:
            while True:
                message = consumer.poll(1)
                if message is None:
                    continue
                if message.error():
                    raise RuntimeError(str(message.error()))
                event = Event.model_validate_json(message.value())
                with db.transaction():
                    db.execute("""INSERT INTO events(event_id, study_id, correlation_id, event_type, event_time, payload)
                                  VALUES (%s,%s,%s,%s,%s,%s::jsonb) ON CONFLICT(event_id) DO NOTHING""",
                               (event.event_id, event.study_id, event.correlation_id, event.event_type,
                                event.event_time, event.model_dump_json()))
                consumer.commit(message=message, asynchronous=False)
    finally:
        consumer.close()

if __name__ == "__main__":
    run()
