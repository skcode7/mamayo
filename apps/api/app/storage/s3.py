from __future__ import annotations

import hashlib

import boto3
from botocore.exceptions import ClientError

from ..config import Settings


class S3Error(RuntimeError):
    pass


class S3NotConfigured(S3Error):
    pass


def fit_key(sport_type: int, external_id: str) -> str:
    return f"coros/fit/{sport_type}/{external_id}.fit"


class S3Storage:
    def __init__(
        self,
        settings: Settings,
        *,
        client=None,
        public_client=None,
    ) -> None:
        self.bucket = settings.s3_bucket
        self.enabled = settings.s3_enabled
        self.auto_create = settings.s3_auto_create_bucket
        self._client = client
        self._public_client = public_client

        if self.enabled and self._client is None:
            self._client = boto3.client(
                "s3",
                endpoint_url=settings.s3_endpoint,
                aws_access_key_id=settings.s3_access_key,
                aws_secret_access_key=settings.s3_secret_key,
                region_name=settings.s3_region,
            )
        if self.enabled and self._public_client is None:
            self._public_client = boto3.client(
                "s3",
                endpoint_url=settings.s3_public_endpoint or settings.s3_endpoint,
                aws_access_key_id=settings.s3_access_key,
                aws_secret_access_key=settings.s3_secret_key,
                region_name=settings.s3_region,
            )

    def ensure_bucket(self) -> None:
        if not self.enabled:
            raise S3NotConfigured("S3 no está configurado.")
        try:
            self._client.head_bucket(Bucket=self.bucket)
            return
        except ClientError as exc:
            code = str(exc.response.get("Error", {}).get("Code", ""))
            if code not in {"404", "NoSuchBucket", "NotFound"}:
                raise S3Error(f"No se pudo verificar el bucket: {code}") from exc
        if not self.auto_create:
            raise S3Error(f"El bucket {self.bucket} no existe.")
        self._client.create_bucket(Bucket=self.bucket)

    def put_bytes(self, key: str, data: bytes, content_type: str) -> tuple[int, str]:
        if not self.enabled:
            raise S3NotConfigured("S3 no está configurado.")
        sha256 = hashlib.sha256(data).hexdigest()
        self._client.put_object(
            Bucket=self.bucket,
            Key=key,
            Body=data,
            ContentType=content_type,
        )
        return len(data), sha256

    def get_bytes(self, key: str) -> bytes:
        if not self.enabled:
            raise S3NotConfigured("S3 no está configurado.")
        response = self._client.get_object(Bucket=self.bucket, Key=key)
        return response["Body"].read()

    def exists(self, key: str) -> bool:
        if not self.enabled:
            return False
        try:
            self._client.head_object(Bucket=self.bucket, Key=key)
            return True
        except ClientError as exc:
            code = str(exc.response.get("Error", {}).get("Code", ""))
            if code in {"404", "NoSuchKey", "NotFound"}:
                return False
            raise S3Error(f"No se pudo verificar el objeto: {code}") from exc

    def presigned_url(self, key: str, expires_in: int = 300) -> str:
        if not self.enabled:
            raise S3NotConfigured("S3 no está configurado.")
        return self._public_client.generate_presigned_url(
            "get_object",
            Params={"Bucket": self.bucket, "Key": key},
            ExpiresIn=expires_in,
        )
