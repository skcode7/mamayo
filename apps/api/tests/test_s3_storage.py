from __future__ import annotations

import hashlib

import pytest
from botocore.exceptions import ClientError
from cryptography.fernet import Fernet

from app.config import Settings
from app.storage.s3 import S3NotConfigured, S3Storage, fit_key


class FakeS3:
    def __init__(self) -> None:
        self.buckets: set[str] = set()
        self.objects: dict[tuple[str, str], tuple[bytes, str]] = {}

    def head_bucket(self, Bucket: str) -> None:
        if Bucket not in self.buckets:
            raise ClientError({"Error": {"Code": "404"}}, "HeadBucket")

    def create_bucket(self, Bucket: str) -> None:
        self.buckets.add(Bucket)

    def put_object(self, Bucket: str, Key: str, Body: bytes, ContentType: str) -> None:
        self.objects[(Bucket, Key)] = (Body, ContentType)

    def head_object(self, Bucket: str, Key: str) -> None:
        if (Bucket, Key) not in self.objects:
            raise ClientError({"Error": {"Code": "404"}}, "HeadObject")

    def generate_presigned_url(self, operation: str, Params: dict, ExpiresIn: int) -> str:
        return f"https://s3.test/{Params['Bucket']}/{Params['Key']}?expires={ExpiresIn}"


def settings_with_s3(**overrides) -> Settings:
    values = {
        "database_url": "sqlite://",
        "coros_mcp_url": "https://mcp.coros.com/mcp",
        "coros_callback_url": "http://localhost:8000/integrations/coros/callback",
        "app_base_url": "http://localhost:5173",
        "token_encryption_key": Fernet.generate_key().decode(),
        "s3_endpoint": "http://minio:9000",
        "s3_public_endpoint": "http://localhost:9000",
        "s3_bucket": "coros-fit",
        "s3_access_key": "minio",
        "s3_secret_key": "minio12345",
        "s3_auto_create_bucket": True,
    }
    values.update(overrides)
    return Settings(_env_file=None, **values)


def test_fit_key_is_stable() -> None:
    assert fit_key(100, "abc") == "coros/fit/100/abc.fit"


def test_put_exists_and_presign() -> None:
    client = FakeS3()
    storage = S3Storage(settings_with_s3(), client=client, public_client=client)
    storage.ensure_bucket()

    data = b"fit-bytes"
    size, sha = storage.put_bytes("coros/fit/100/a.fit", data, "application/octet-stream")

    assert size == len(data)
    assert sha == hashlib.sha256(data).hexdigest()
    assert storage.exists("coros/fit/100/a.fit") is True
    assert "expires=300" in storage.presigned_url("coros/fit/100/a.fit", 300)
    assert "coros-fit" in client.buckets


def test_disabled_storage_rejects_operations() -> None:
    settings = Settings(
        _env_file=None,
        database_url="sqlite://",
        coros_mcp_url="https://mcp.coros.com/mcp",
        coros_callback_url="http://localhost:8000/integrations/coros/callback",
        app_base_url="http://localhost:5173",
        token_encryption_key=Fernet.generate_key().decode(),
    )
    storage = S3Storage(settings)
    assert storage.enabled is False
    with pytest.raises(S3NotConfigured):
        storage.put_bytes("key", b"data", "application/octet-stream")


def test_invalid_client_configuration_disables_storage(monkeypatch) -> None:
    def fail_client(*args, **kwargs):
        raise ValueError("Invalid endpoint: s3.example.com")

    monkeypatch.setattr("app.storage.s3.boto3.client", fail_client)

    storage = S3Storage(settings_with_s3(s3_endpoint="s3.example.com"))

    assert storage.enabled is False
    assert "S3_ENDPOINT" in storage.unavailable_reason
    assert "S3_REGION" in storage.unavailable_reason
    with pytest.raises(S3NotConfigured, match="S3_ENDPOINT"):
        storage.presigned_url("coros/fit/100/a.fit")
