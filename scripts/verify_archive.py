"""Verify actual DICOM object bytes referenced by received Kafka events."""

import hashlib
import json
import os
import time
from uuid import uuid4

import boto3
from botocore.config import Config
from confluent_kafka import Consumer, TopicPartition
from services.events import Event


def verify(bootstrap: str, endpoint: str, bucket: str, allow_unarchived: bool = False):
    s3 = boto3.client(
        "s3",
        endpoint_url=endpoint,
        region_name="us-east-1",
        config=Config(
            signature_version="s3v4",
            s3={"addressing_style": "path"},
            connect_timeout=3,
            read_timeout=15,
            retries={"total_max_attempts": 2, "mode": "standard"},
        ),
    )
    consumer = Consumer(
        {
            "bootstrap.servers": bootstrap,
            "group.id": f"hidden-archive-audit-{uuid4().hex}",
            "enable.auto.commit": False,
        }
    )
    verified = set()
    total_bytes = 0
    try:
        partitions = (
            consumer.list_topics("study.received", timeout=10)
            .topics["study.received"]
            .partitions
        )
        endings, assignments = {}, []
        for partition in partitions:
            low, high = consumer.get_watermark_offsets(
                TopicPartition("study.received", partition), timeout=5
            )
            if high > low:
                endings[partition] = high
                assignments.append(TopicPartition("study.received", partition, low))
        consumer.assign(assignments)
        deadline = time.perf_counter() + 120
        while endings and time.perf_counter() < deadline:
            message = consumer.poll(1)
            if message is None or message.error() or message.partition() not in endings:
                continue
            event = Event.model_validate_json(message.value())
            if not event.archive_key and not allow_unarchived:
                raise RuntimeError("archive key absent from received event")
            if event.archive_key and event.archive_key not in verified:
                response = s3.get_object(Bucket=bucket, Key=event.archive_key)
                digest = hashlib.sha256()
                count = 0
                try:
                    for part in response["Body"].iter_chunks(chunk_size=1024 * 1024):
                        digest.update(part)
                        count += len(part)
                finally:
                    response["Body"].close()
                expected = event.archive_key.removeprefix("dicom/").removesuffix(".dcm")
                if (
                    digest.hexdigest() != expected
                    or response["Metadata"].get("sha256") != expected
                ):
                    raise RuntimeError("archived object checksum mismatch")
                verified.add(event.archive_key)
                total_bytes += count
            if message.offset() + 1 >= endings[message.partition()]:
                del endings[message.partition()]
        if endings:
            raise TimeoutError("archive verification timed out")
    finally:
        consumer.close()
    return {"verified_objects": len(verified), "verified_bytes": total_bytes}


if __name__ == "__main__":
    print(
        json.dumps(
            verify(
                os.environ["KAFKA_BOOTSTRAP"],
                os.environ["IMAGE_ARCHIVE_ENDPOINT"],
                os.environ["IMAGE_ARCHIVE_BUCKET"],
                allow_unarchived=os.getenv("VERIFY_ARCHIVE_ALLOW_UNARCHIVED") == "1",
            ),
            indent=2,
        )
    )
