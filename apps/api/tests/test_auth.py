from __future__ import annotations

import asyncio
import hashlib
import json
from datetime import timedelta

import httpx
import pytest
from fastapi.testclient import TestClient

from app.auth.deps import get_auth_service
from app.auth.nopass import NopassOtpProvider
from app.auth.service import (
    AuthService,
    InvalidCodeError,
    RateLimitedError,
    SetupClosedError,
    SetupForbiddenError,
)
from app.models import AuthSession
from app.time import as_utc, utcnow


class FakeProvider:
    def __init__(self, valid: bool = True) -> None:
        self.valid = valid
        self.requests: list[str] = []
        self.validations: list[tuple[str, int]] = []

    async def request_code(self, email: str) -> None:
        self.requests.append(email)

    async def validate_code(self, email: str, code: int) -> bool:
        self.validations.append((email, code))
        return self.valid


def auth_settings(settings, **overrides):
    return settings.model_copy(
        update={
            "auth_email": "owner@example.com",
            "auth_setup_token": "setup-token",
            "auth_cookie_secure": True,
            "nopassme_api_key": "nopass-key",
            **overrides,
        }
    )


def test_nopass_provider_request_and_validate(settings) -> None:
    seen: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(
            {
                "path": request.url.path,
                "key": request.headers.get("X-Api-Key"),
                "body": json.loads(request.content),
            }
        )
        if request.url.path.endswith("/verify/init"):
            return httpx.Response(201, json={"success": True})
        return httpx.Response(200, json={"success": True})

    provider = NopassOtpProvider(
        auth_settings(settings),
        client=httpx.AsyncClient(transport=httpx.MockTransport(handler)),
    )

    async def run():
        await provider.request_code("owner@example.com")
        assert await provider.validate_code("owner@example.com", 123456)

    asyncio.run(run())

    assert seen[0]["path"] == "/v1/verify/init"
    assert seen[0]["key"] == "nopass-key"
    assert seen[0]["body"]["target"] == "owner@example.com"
    assert "%code%" in seen[0]["body"]["content"]
    assert seen[1]["path"] == "/v1/verify/validate"
    assert seen[1]["body"]["code"] == 123456


def test_auth_service_setup_verify_and_logout(session, settings) -> None:
    provider = FakeProvider()
    current = auth_settings(settings, auth_email=None)
    service = AuthService(session, current, provider)

    asyncio.run(service.setup("Owner@Example.com", "setup-token", "127.0.0.1"))

    assert service.configured_email() == "owner@example.com"
    assert provider.requests == ["owner@example.com"]

    token, row = asyncio.run(
        service.verify(123456, "127.0.0.1", "pytest")
    )
    assert as_utc(row.expires_at) > utcnow()
    assert service.current_session(token) is not None
    service.logout(token)
    assert service.current_session(token) is None


def test_auth_service_setup_requires_valid_token(session, settings) -> None:
    service = AuthService(
        session,
        auth_settings(settings, auth_email=None),
        FakeProvider(),
    )

    with pytest.raises(SetupForbiddenError):
        asyncio.run(service.setup("owner@example.com", "wrong", "127.0.0.1"))


def test_auth_service_setup_closed_with_env_email(session, settings) -> None:
    service = AuthService(session, auth_settings(settings), FakeProvider())

    with pytest.raises(SetupClosedError):
        asyncio.run(service.setup("owner@example.com", "setup-token", "127.0.0.1"))


def test_auth_service_invalid_code(session, settings) -> None:
    service = AuthService(
        session,
        auth_settings(settings),
        FakeProvider(valid=False),
    )

    with pytest.raises(InvalidCodeError):
        asyncio.run(service.verify(999999, "127.0.0.1", None))


def test_auth_service_rate_limit(session, settings) -> None:
    provider = FakeProvider()
    service = AuthService(session, auth_settings(settings), provider)

    for _ in range(3):
        asyncio.run(service.request_code("127.0.0.1"))

    with pytest.raises(RateLimitedError):
        asyncio.run(service.request_code("127.0.0.1"))

    assert len(provider.requests) == 3


def test_auth_service_expired_session(session, settings) -> None:
    token = "expired"
    session.add(
        AuthSession(
            token_hash=hashlib.sha256(token.encode()).hexdigest(),
            expires_at=utcnow() - timedelta(seconds=1),
        )
    )
    session.commit()

    service = AuthService(session, auth_settings(settings), FakeProvider())

    assert service.current_session(token) is None


def test_auth_router_protects_api_and_creates_cookie(app, session, settings) -> None:
    provider = FakeProvider()
    current = auth_settings(settings, auth_email=None)
    service = AuthService(session, current, provider)
    app.dependency_overrides[get_auth_service] = lambda: service
    client = TestClient(app, base_url="https://testserver")

    assert client.get("/activities").status_code == 401

    setup = client.post(
        "/auth/setup",
        json={"email": "owner@example.com", "setup_token": "setup-token"},
    )
    assert setup.status_code == 202
    verify = client.post("/auth/verify", json={"code": 123456})
    assert verify.status_code == 200
    assert "mamayo_session=" in verify.headers["set-cookie"]
    assert "HttpOnly" in verify.headers["set-cookie"]
    assert "Secure" in verify.headers["set-cookie"]

    assert client.get("/dashboard/summary").status_code == 200
    assert client.post("/auth/logout").status_code == 204
    assert client.get("/dashboard/summary").status_code == 401
