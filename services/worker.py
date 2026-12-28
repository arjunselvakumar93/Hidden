import io
import logging
import os
import time

import httpx
import pydicom
import torch
from confluent_kafka import Consumer, Producer
from monai.transforms import Resize, ScaleIntensity

from services.config import KAFKA, ORTHANC, ORTHANC_AUTH
from services.events import Event

def run():
    model_path = os.environ["MODEL_PATH"]
    version = os.environ["MODEL_VERSION"]
    model = torch.jit.load(model_path, map_location="cpu").eval()
    torch.set_num_threads(2)
    consumer = Consumer({"bootstrap.servers": KAFKA, "group.id": "hidden-inference-v1",
                         "enable.auto.commit": False, "auto.offset.reset": "earliest",
                         "max.poll.interval.ms": 300000})
    producer = Producer({"bootstrap.servers": KAFKA, "enable.idempotence": True})
    consumer.subscribe(["inference.requested"])
    try:
        with httpx.Client(base_url=ORTHANC, auth=ORTHANC_AUTH, timeout=30) as client:
            while True:
                message = consumer.poll(1)
                if message is None:
                    continue
                if message.error():
                    raise RuntimeError(str(message.error()))
                event = Event.model_validate_json(message.value())
                started = time.monotonic()
                try:
                    response = client.get(f"/instances/{event.instance_id}/file")
                    response.raise_for_status()
                    ds = pydicom.dcmread(io.BytesIO(response.content))
                    pixels = torch.as_tensor(ds.pixel_array.astype("float32"))
                    if pixels.ndim != 2:
                        raise ValueError("single frame grayscale required")
                    if ds.PhotometricInterpretation == "MONOCHROME1":
                        pixels = pixels.max() - pixels
                    image = Resize((224, 224))(ScaleIntensity()(pixels.unsqueeze(0)))
                    with torch.inference_mode():
                        score = torch.sigmoid(model(image.unsqueeze(0)).reshape(-1)[0]).item()
                    result = event.transition("inference.completed", score=score, model_version=version,
                                              duration_ms=(time.monotonic()-started)*1000)
                except (ValueError, RuntimeError, httpx.HTTPError):
                    logging.warning("Inference failed for correlation %s", event.correlation_id)
                    result = event.transition("inference.failed", error_code="inference_error", model_version=version)
                errors = []
                producer.produce(result.event_type, key=str(result.correlation_id), value=result.model_dump_json(),
                                 on_delivery=lambda error, _: errors.append(error) if error else None)
                if producer.flush(30) or errors:
                    raise RuntimeError("result delivery failed")
                consumer.commit(message=message, asynchronous=False)
    finally:
        consumer.close()

if __name__ == "__main__":
    run()
