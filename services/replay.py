import argparse
import time
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

import httpx
from confluent_kafka import Producer

from services.archive import ImageArchive
from services.dicom import inspect
from services.config import KAFKA, ORTHANC, ORTHANC_AUTH
from services.events import Event, now
from services.kafka_io import publish


def replay(directory: Path, rate: float, repeat: bool):
    if rate <= 0:
        raise ValueError("rate must be positive")
    paths = sorted(directory.rglob("*.dcm"))
    if not paths:
        raise ValueError("no DICOM files found")
    archive = ImageArchive.from_environment()
    producer = Producer({"bootstrap.servers": KAFKA, "enable.idempotence": True})
    with httpx.Client(base_url=ORTHANC, auth=ORTHANC_AUTH, timeout=30) as client:
        while True:
            for path in paths:
                started = time.monotonic()
                study_id, modality = inspect(path)
                content = path.read_bytes()
                response = client.post(
                    "/instances",
                    content=content,
                    headers={"Content-Type": "application/dicom"},
                )
                response.raise_for_status()
                instance = response.json()["ID"]
                archive_key = archive.store(content) if archive else None
                correlation = uuid5(NAMESPACE_URL, f"{study_id}:{instance}")
                event = Event(
                    event_id=uuid5(NAMESPACE_URL, f"{correlation}:study.received"),
                    correlation_id=correlation,
                    trace_id=correlation,
                    study_id=study_id,
                    instance_id=instance,
                    modality=modality,
                    event_type="study.received",
                    event_time=now(),
                    received_at=now(),
                    archive_key=archive_key,
                )
                publish(
                    producer,
                    event.event_type,
                    str(event.correlation_id),
                    event.model_dump_json(),
                )
                time.sleep(max(0, 1 / rate - (time.monotonic() - started)))
            if not repeat:
                return


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--rate", type=float, default=1)
    parser.add_argument("--repeat", action="store_true")
    args = parser.parse_args()
    replay(args.directory, args.rate, args.repeat)
