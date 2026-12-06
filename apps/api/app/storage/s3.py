from __future__ import annotations

import hashlib
import logging

import boto3
from botocore.exceptions import ClientError

from ..config import Settings

logger = logging.getLogger(__name__)

S3_NOT_CONFIGURED = "S3 no configurado."
S3_INVALID_CONFIG = "Configuración S3 inválida; revisa S3_ENDPOINT y S3_REGION."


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
        self.unavailable_reason = S3_NOT_CONFIGURED

        if not self.enabled:
            return

        try:
            if self._client is None:
                self._client = boto3.client(
                    "s3",
                    endpoint_url=settings.s3_endpoint,
                    aws_access_key_id=settings.s3_access_key,
                    aws_secret_access_key=settings.s3_secret_key,
                    region_name=settings.s3_region,
                )
            if self._public_client is None:
                self._public_client = boto3.client(
                    "s3",
                    endpoint_url=settings.s3_public_endpoint or settings.s3_endpoint,
                    aws_access_key_id=settings.s3_access_key,
                    aws_secret_access_key=settings.s3_secret_key,
                    region_name=settings.s3_region,
                )
        except Exception:
            logger.exception("No se pudo inicializar el cliente S3.")
            self.enabled = False
            self._client = None
            self._public_client = None
            self.unavailable_reason = S3_INVALID_CONFIG
            return

        self.unavailable_reason = ""

    def _require_client(self):
        if not self.enabled or self._client is None:
            raise S3NotConfigured(self.unavailable_reason)
        return self._client

    def _require_public_client(self):
        if not self.enabled or self._public_client is None:
            raise S3NotConfigured(self.unavailable_reason)
        return self._public_client

    def ensure_bucket(self) -> None:
        client = self._require_client()
        try:
            client.head_bucket(Bucket=self.bucket)
            return
        except ClientError as exc:
            code = str(exc.response.get("Error", {}).get("Code", ""))
            if code not in {"404", "NoSuchBucket", "NotFound"}:
                raise S3Error(f"No se pudo verificar el bucket: {code}") from exc
        if not self.auto_create:
            raise S3Error(f"El bucket {self.bucket} no existe.")
        client.create_bucket(Bucket=self.bucket)

    def put_bytes(self, key: str, data: bytes, content_type: str) -> tuple[int, str]:
        client = self._require_client()
        sha256 = hashlib.sha256(data).hexdigest()
        client.put_object(
            Bucket=self.bucket,
            Key=key,
            Body=data,
            ContentType=content_type,
        )
        return len(data), sha256

    def get_bytes(self, key: str) -> bytes:
        client = self._require_client()
        response = client.get_object(Bucket=self.bucket, Key=key)
        return response["Body"].read()

    def exists(self, key: str) -> bool:
        if not self.enabled or self._client is None:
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
        client = self._require_public_client()
        return client.generate_presigned_url(
            "get_object",
            Params={"Bucket": self.bucket, "Key": key},
            ExpiresIn=expires_in,
        )
