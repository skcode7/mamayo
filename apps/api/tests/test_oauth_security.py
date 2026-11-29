from __future__ import annotations

import httpx
import pytest

from app.coros.oauth import (
    ClientRegistration,
    CorosOAuthService,
    Discovery,
    TokenExchangeError,
)


def test_token_error_does_not_leak_response_values(settings) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            400,
            json={"error": "invalid_grant", "access_token": "no-debe-salir"},
        )

    http = httpx.Client(transport=httpx.MockTransport(handler))
    service = CorosOAuthService(settings, client=http)
    discovery = Discovery(
        {},
        {
            "issuer": "https://auth.coros.com",
            "token_endpoint": "https://auth.coros.com/token",
        },
    )
    registration = ClientRegistration(
        client_id="client-1",
        client_secret=None,
        token_endpoint_auth_method="none",
    )

    with pytest.raises(TokenExchangeError) as excinfo:
        service.exchange_code(
            discovery,
            registration,
            code="code-1",
            verifier="verifier-1",
            callback_url="http://localhost:8000/integrations/coros/callback",
        )

    assert "no-debe-salir" not in str(excinfo.value)
    assert "HTTP 400" in str(excinfo.value)
    http.close()
