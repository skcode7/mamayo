from __future__ import annotations

import hashlib
import os
from datetime import timedelta
from urllib.parse import parse_qs

import httpx
import pytest
from cryptography.fernet import Fernet

os.environ.setdefault("DATABASE_URL", "sqlite://")
os.environ.setdefault("COROS_MCP_URL", "https://mcp.coros.com/mcp")
os.environ.setdefault(
    "COROS_CALLBACK_URL", "http://localhost:8000/integrations/coros/callback"
)
os.environ.setdefault("APP_BASE_URL", "http://localhost:5173")
os.environ.setdefault("TOKEN_ENCRYPTION_KEY", Fernet.generate_key().decode())
os.environ.setdefault("CORS_ORIGINS", "http://localhost:5173")

from fastapi.testclient import TestClient  # noqa: E402

from app.auth.cookies import COOKIE_NAME  # noqa: E402
from app.config import Settings  # noqa: E402
from app.db import Base  # noqa: E402
from app.deps import get_oauth_service  # noqa: E402
from app.main import create_app  # noqa: E402
from app.models import AuthSession  # noqa: E402
from app.time import utcnow  # noqa: E402


class FakeCoros:
    def __init__(self) -> None:
        self.requests: list[tuple[str, str, dict]] = []
        self.reject_refresh = False
        self.registration_available = True

    def handler(self, request: httpx.Request) -> httpx.Response:
        if request.method == "POST" and str(request.url) == "https://mcp.coros.com/mcp":
            return httpx.Response(
                401,
                headers={
                    "WWW-Authenticate": (
                        'Bearer resource_metadata="https://auth.coros.com/'
                        '.well-known/oauth-protected-resource/mcp"'
                    )
                },
            )
        if request.url.path == "/.well-known/oauth-protected-resource/mcp":
            return httpx.Response(
                200,
                json={
                    "resource": "https://mcp.coros.com/mcp",
                    "authorization_servers": ["https://auth.coros.com"],
                },
            )
        if request.url.path == "/.well-known/oauth-authorization-server":
            metadata = {
                "issuer": "https://auth.coros.com",
                "authorization_endpoint": "https://auth.coros.com/authorize",
                "token_endpoint": "https://auth.coros.com/token",
                "code_challenge_methods_supported": ["S256"],
                "grant_types_supported": ["authorization_code", "refresh_token"],
            }
            if self.registration_available:
                metadata["registration_endpoint"] = "https://auth.coros.com/register"
            return httpx.Response(200, json=metadata)
        if request.url.path == "/register":
            return httpx.Response(
                201,
                json={
                    "client_id": "client-1",
                    "client_secret": "secret-1",
                    "token_endpoint_auth_method": "client_secret_post",
                },
            )
        if request.url.path == "/token":
            form = {
                key: values[0]
                for key, values in parse_qs(request.content.decode()).items()
            }
            self.requests.append((request.method, str(request.url), form))
            if self.reject_refresh and form.get("grant_type") == "refresh_token":
                return httpx.Response(400, json={"error": "invalid_grant"})
            if form.get("grant_type") == "refresh_token":
                return httpx.Response(
                    200,
                    json={
                        "access_token": "access-2",
                        "refresh_token": "refresh-2",
                        "token_type": "Bearer",
                        "expires_in": 3600,
                        "scope": "openid",
                    },
                )
            return httpx.Response(
                200,
                json={
                    "access_token": "access-1",
                    "refresh_token": "refresh-1",
                    "token_type": "Bearer",
                    "expires_in": 3600,
                    "scope": "openid",
                },
            )
        return httpx.Response(404)


@pytest.fixture
def settings(tmp_path) -> Settings:
    return Settings(
        database_url=f"sqlite:///{tmp_path}/test.db",
        coros_mcp_url="https://mcp.coros.com/mcp",
        coros_callback_url="http://localhost:8000/integrations/coros/callback",
        app_base_url="http://localhost:5173",
        token_encryption_key=Fernet.generate_key().decode(),
        cors_origins="http://localhost:5173",
    )


@pytest.fixture
def app(settings):
    application = create_app(settings)
    Base.metadata.create_all(application.state.engine)
    yield application
    application.dependency_overrides.clear()
    Base.metadata.drop_all(application.state.engine)


@pytest.fixture
def client(app):
    token = "test-session-token"
    with app.state.session_factory() as session:
        session.add(
            AuthSession(
                token_hash=hashlib.sha256(token.encode()).hexdigest(),
                expires_at=utcnow() + timedelta(days=30),
            )
        )
        session.commit()
    test_client = TestClient(app)
    test_client.cookies.set(COOKIE_NAME, token)
    return test_client


@pytest.fixture
def session(app):
    db = app.state.session_factory()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def fake_coros() -> FakeCoros:
    return FakeCoros()


@pytest.fixture
def oauth(fake_coros, settings):
    from app.coros.oauth import CorosOAuthService

    http = httpx.Client(transport=httpx.MockTransport(fake_coros.handler))
    service = CorosOAuthService(settings, client=http)
    yield service
    http.close()


@pytest.fixture
def oauth_client(app, client, oauth):
    app.dependency_overrides[get_oauth_service] = lambda: oauth
    yield client
    app.dependency_overrides.clear()
