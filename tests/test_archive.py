import hashlib

import pytest

from services.archive import ImageArchive


class BucketClient:
    def __init__(self):
        self.objects = {}

    def put_object(self, **args):
        self.objects[(args["Bucket"], args["Key"])] = args

    def head_object(self, **args):
        item = self.objects[(args["Bucket"], args["Key"])]
        return {"ContentLength": len(item["Body"]), "Metadata": item["Metadata"]}


def test_archive_content_key_is_idempotent(monkeypatch):
    client = BucketClient()
    monkeypatch.setattr("services.archive.boto3.client", lambda *args, **kwargs: client)
    archive = ImageArchive("http://127.0.0.1:19000", "hidden-imaging")
    data = b"synthetic-dicom"
    expected = f"dicom/{hashlib.sha256(data).hexdigest()}.dcm"
    assert archive.store(data) == expected
    assert archive.store(data) == expected
    assert len(client.objects) == 1


def test_partial_archive_configuration_rejected(monkeypatch):
    monkeypatch.setenv("IMAGE_ARCHIVE_ENDPOINT", "http://127.0.0.1:19000")
    monkeypatch.delenv("IMAGE_ARCHIVE_BUCKET", raising=False)
    with pytest.raises(ValueError):
        ImageArchive.from_environment()
