from __future__ import annotations

from urllib.parse import parse_qs, urlparse

import httpx
import pytest

from app.coros.oauth import (
    CorosOAuthService,
    DiscoveryError,
    RegistrationUnavailableError,
    code_challenge,
)


def test_code_challenge_is_deterministic() -> None:
    challenge = code_challenge("verifier")
    assert len(challenge) == 43
    assert challenge == code_challenge("verifier")
    assert challenge != code_challenge("otro")


def test_discovery_and_registration(oauth, fake_coros) -> None:
    discovery = oauth.discover()
    assert discovery.issuer == "https://auth.coros.com"
    assert discovery.token_endpoint == "https://auth.coros.com/token"

    registration = oauth.register_client(
        "http://localhost:8000/integrations/coros/callback"
    )
    assert registration.client_id == "client-1"
    assert registration.client_secret == "secret-1"


def test_authorization_url_contains_pkce(oauth) -> None:
    discovery = oauth.discover()
    registration = oauth.register_client(
        "http://localhost:8000/integrations/coros/callback"
    )

    url = oauth.authorization_url(
        discovery,
        registration,
        state="state-1",
        verifier="verifier-1",
        callback_url="http://localhost:8000/integrations/coros/callback",
    )

    query = parse_qs(urlparse(url).query)
    assert query["state"] == ["state-1"]
    assert query["code_challenge_method"] == ["S256"]
    assert query["redirect_uri"] == [
        "http://localhost:8000/integrations/coros/callback"
    ]
    assert query["resource"] == ["https://mcp.coros.com/mcp"]


def test_exchange_and_refresh(oauth, fake_coros) -> None:
    discovery = oauth.discover()
    registration = oauth.register_client(
        "http://localhost:8000/integrations/coros/callback"
    )

    tokens = oauth.exchange_code(
        discovery,
        registration,
        code="code-1",
        verifier="verifier-1",
        callback_url="http://localhost:8000/integrations/coros/callback",
    )
    assert tokens.access_token == "access-1"
    assert tokens.refresh_token == "refresh-1"

    refreshed = oauth.refresh(discovery, registration, refresh_token="refresh-1")
    assert refreshed.access_token == "access-2"
    assert refreshed.refresh_token == "refresh-2"


def test_registration_unavailable(oauth, fake_coros) -> None:
    fake_coros.registration_available = False
    with pytest.raises(RegistrationUnavailableError):
        oauth.register_client("http://localhost:8000/integrations/coros/callback")


def test_discovery_requires_401(settings) -> None:
    transport = httpx.MockTransport(lambda request: httpx.Response(200))
    http = httpx.Client(transport=transport)
    service = CorosOAuthService(settings, client=http)
    with pytest.raises(DiscoveryError):
        service.discover()
    http.close()
