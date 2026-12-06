from __future__ import annotations

import pytest
from cryptography.fernet import Fernet
from pydantic import ValidationError

from app.config import Settings


def valid_settings(**overrides) -> dict:
    values = {
        "database_url": "sqlite://",
        "coros_mcp_url": "https://mcp.coros.com/mcp",
        "coros_callback_url": "http://localhost:8000/integrations/coros/callback",
        "app_base_url": "http://localhost:5173",
        "token_encryption_key": Fernet.generate_key().decode(),
    }
    values.update(overrides)
    return values


def test_missing_required_field_fails(monkeypatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    values = valid_settings()
    values.pop("database_url")
    with pytest.raises(ValidationError):
        Settings(_env_file=None, **values)


def test_invalid_encryption_key_fails() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, **valid_settings(token_encryption_key="no-es-fernet"))


def test_cors_origins_are_split() -> None:
    settings = Settings(
        _env_file=None,
        **valid_settings(cors_origins="http://a.test, http://b.test"),
    )
    assert settings.cors_origin_list == ["http://a.test", "http://b.test"]


def test_s3_endpoint_without_scheme_gets_https() -> None:
    settings = Settings(
        _env_file=None,
        **valid_settings(s3_endpoint="s3.eu-central-003.backblazeb2.com"),
    )
    assert settings.s3_endpoint == "https://s3.eu-central-003.backblazeb2.com"


def test_s3_endpoint_preserves_scheme_and_trims() -> None:
    settings = Settings(
        _env_file=None,
        **valid_settings(
            s3_endpoint="  http://minio:9000/  ",
            s3_public_endpoint="https://s3.example.com/",
        ),
    )
    assert settings.s3_endpoint == "http://minio:9000"
    assert settings.s3_public_endpoint == "https://s3.example.com"


def test_empty_s3_endpoint_becomes_none() -> None:
    settings = Settings(
        _env_file=None,
        **valid_settings(s3_endpoint="   "),
    )
    assert settings.s3_endpoint is None
