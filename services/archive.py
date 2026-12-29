"""Optional S3-compatible archive for approved, privacy-screened DICOM copies."""

import hashlib
import os

import boto3
from botocore.config import Config


class ImageArchive:
    def __init__(self, endpoint: str, bucket: str):
        self.bucket = bucket
        self.client = boto3.client(
            "s3",
            endpoint_url=endpoint,
            region_name=os.getenv("AWS_REGION", "us-east-1"),
            config=Config(
                signature_version="s3v4",
                s3={"addressing_style": "path"},
                connect_timeout=3,
                read_timeout=30,
                retries={"max_attempts": 3, "mode": "standard"},
            ),
        )

    def store(self, content: bytes) -> str:
        digest = hashlib.sha256(content).hexdigest()
        key = f"dicom/{digest}.dcm"
        self.client.put_object(
            Bucket=self.bucket,
            Key=key,
            Body=content,
            ContentType="application/dicom",
            Metadata={"sha256": digest},
        )
        stored = self.client.head_object(Bucket=self.bucket, Key=key)
        if (
            stored["ContentLength"] != len(content)
            or stored["Metadata"].get("sha256") != digest
        ):
            raise RuntimeError("DICOM archive verification failed")
        return key

    @classmethod
    def from_environment(cls):
        endpoint = os.getenv("IMAGE_ARCHIVE_ENDPOINT")
        bucket = os.getenv("IMAGE_ARCHIVE_BUCKET")
        if not endpoint and not bucket:
            return None
        if not endpoint or not bucket:
            raise ValueError(
                "Both IMAGE_ARCHIVE_ENDPOINT and IMAGE_ARCHIVE_BUCKET are required"
            )
        return cls(endpoint, bucket)
