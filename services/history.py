"""Read aggregate snapshot metadata from the configured Iceberg JDBC and S3 catalog."""

import json
from urllib.parse import urlparse

import boto3
from botocore.config import Config
import psycopg

from services.config import DATABASE


def inspect(endpoint):
    client = boto3.client(
        "s3",
        endpoint_url=endpoint,
        region_name="us-east-1",
        config=Config(
            s3={"addressing_style": "path"},
            connect_timeout=3,
            read_timeout=8,
            retries={"max_attempts": 1},
        ),
    )
    with psycopg.connect(DATABASE) as db:
        tables = db.execute(
            "SELECT table_name, metadata_location FROM iceberg_tables WHERE table_namespace='hidden'"
        ).fetchall()
    result = []
    for name, location in tables:
        uri = urlparse(location)
        response = client.get_object(Bucket=uri.netloc, Key=uri.path.lstrip("/"))
        try:
            metadata = json.load(response["Body"])
        finally:
            response["Body"].close()
        snapshots = [
            {
                "snapshot_id": snapshot["snapshot-id"],
                "operation": snapshot["summary"]["operation"],
                "total_records": snapshot["summary"].get("total-records"),
                "data_files": snapshot["summary"].get("total-data-files"),
            }
            for snapshot in metadata["snapshots"]
        ]
        result.append(
            {
                "table": name,
                "current_snapshot": metadata["current-snapshot-id"],
                "snapshot_count": len(snapshots),
                "snapshots": snapshots,
            }
        )
    return result
