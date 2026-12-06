from __future__ import annotations

from functools import lru_cache

from cryptography.fernet import Fernet
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    database_url: str
    coros_mcp_url: str
    coros_callback_url: str
    app_base_url: str
    token_encryption_key: str
    cors_origins: str = "http://localhost:5173"
    coros_scope: str = "openid mcp.tools offline_access"
    s3_endpoint: str | None = None
    s3_public_endpoint: str | None = None
    s3_bucket: str | None = None
    s3_access_key: str | None = None
    s3_secret_key: str | None = None
    s3_region: str = "us-east-1"
    s3_auto_create_bucket: bool = False
    openrouter_api_key: str | None = None
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_app_name: str = "Mamayo"
    openrouter_site_url: str | None = None
    auth_email: str | None = None
    auth_setup_token: str | None = None
    auth_session_days: int = 30
    auth_cookie_secure: bool = False
    nopassme_api_key: str | None = None
    nopassme_api_url: str = "https://api.nopass.me/v1"

    @field_validator("token_encryption_key")
    @classmethod
    def validate_encryption_key(cls, value: str) -> str:
        try:
            Fernet(value.encode())
        except (ValueError, TypeError) as exc:
            raise ValueError(
                "TOKEN_ENCRYPTION_KEY debe ser una clave Fernet válida."
            ) from exc
        return value

    @field_validator("coros_callback_url", "app_base_url")
    @classmethod
    def validate_url(cls, value: str) -> str:
        if not value.startswith(("http://", "https://")):
            raise ValueError("La URL debe empezar con http:// o https://.")
        return value.rstrip("/")

    @field_validator("s3_endpoint", "s3_public_endpoint")
    @classmethod
    def normalize_s3_endpoint(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip()
        if not normalized:
            return None
        if not normalized.startswith(("http://", "https://")):
            normalized = f"https://{normalized}"
        return normalized.rstrip("/")

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def s3_enabled(self) -> bool:
        return all(
            [
                self.s3_endpoint,
                self.s3_bucket,
                self.s3_access_key,
                self.s3_secret_key,
            ]
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
