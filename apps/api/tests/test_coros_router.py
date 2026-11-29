from __future__ import annotations

from urllib.parse import parse_qs, urlparse

from sqlalchemy import select

from app.coros.repository import ConnectionRepository
from app.models import CorosConnection, CorosOAuthState


def start_authorization(oauth_client) -> tuple[str, str]:
    response = oauth_client.get(
        "/integrations/coros/authorize", follow_redirects=False
    )
    assert response.status_code == 302
    location = response.headers["location"]
    query = parse_qs(urlparse(location).query)
    return query["state"][0], location


def test_health(client) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_authorize_redirects_and_stores_state(oauth_client, session) -> None:
    state, location = start_authorization(oauth_client)

    assert location.startswith("https://auth.coros.com/authorize?")
    query = parse_qs(urlparse(location).query)
    assert query["code_challenge_method"] == ["S256"]
    assert query["redirect_uri"] == [
        "http://localhost:8000/integrations/coros/callback"
    ]

    row = session.scalar(select(CorosOAuthState).where(CorosOAuthState.state == state))
    assert row is not None
    assert row.code_verifier
    connection = session.scalar(select(CorosConnection))
    assert connection is not None
    assert connection.client_id == "client-1"


def test_callback_completes_connection(oauth_client, session, app) -> None:
    state, _ = start_authorization(oauth_client)

    response = oauth_client.get(
        f"/integrations/coros/callback?code=code-1&state={state}",
        follow_redirects=False,
    )
    assert response.status_code == 302
    assert "coros=connected" in response.headers["location"]

    status = oauth_client.get("/integrations/coros/status").json()
    assert status["connected"] is True
    assert status["needs_reauth"] is False
    assert status["account_label"] == "auth.coros.com"
    assert "access_token" not in status
    assert "refresh_token" not in status

    session.expire_all()
    row = ConnectionRepository(session).get()
    tokens = app.state.cipher.decrypt_json(row.encrypted_tokens)
    assert tokens["access_token"] == "access-1"
    assert tokens["refresh_token"] == "refresh-1"


def test_callback_rejects_invalid_state(oauth_client) -> None:
    response = oauth_client.get(
        "/integrations/coros/callback?code=code-1&state=bogus",
        follow_redirects=False,
    )
    assert response.status_code == 302
    assert "reason=state" in response.headers["location"]


def test_callback_handles_authorization_error(oauth_client) -> None:
    response = oauth_client.get(
        "/integrations/coros/callback?error=access_denied",
        follow_redirects=False,
    )
    assert response.status_code == 302
    assert "reason=authorization" in response.headers["location"]


def test_status_without_connection(client) -> None:
    response = client.get("/integrations/coros/status")
    assert response.status_code == 200
    assert response.json() == {
        "connected": False,
        "needs_reauth": False,
        "expires_at": None,
        "account_label": None,
    }


def test_disconnect_is_idempotent(oauth_client) -> None:
    state, _ = start_authorization(oauth_client)
    oauth_client.get(
        f"/integrations/coros/callback?code=code-1&state={state}",
        follow_redirects=False,
    )

    first = oauth_client.delete("/integrations/coros")
    second = oauth_client.delete("/integrations/coros")

    assert first.status_code == 200
    assert second.status_code == 200
    assert second.json() == {"connected": False}
    assert oauth_client.get("/integrations/coros/status").json()["connected"] is False
