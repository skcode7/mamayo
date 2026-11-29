from __future__ import annotations

from datetime import timedelta

import pytest

from app.coros.oauth import CorosOAuthError
from app.coros.repository import ConnectionRepository
from app.coros.tokens import CorosNotConnectedError, CorosTokenManager
from app.time import utcnow


def seed_connection(session, cipher, *, expires_at, refresh_token="refresh-1"):
    repo = ConnectionRepository(session)
    repo.save_client(
        client_id="client-1",
        encrypted_client_secret=cipher.encrypt_json({"client_secret": "secret-1"}),
        token_endpoint_auth_method="client_secret_post",
        account_label="mcpus.coros.com",
    )
    tokens = {
        "access_token": "access-1",
        "refresh_token": refresh_token,
        "token_type": "Bearer",
        "scope": "openid",
        "expires_at": expires_at.isoformat(),
    }
    repo.save_tokens(
        encrypted_tokens=cipher.encrypt_json(tokens),
        expires_at=expires_at,
    )
    return repo


def test_valid_token_is_reused(app, session, settings, oauth, fake_coros) -> None:
    cipher = app.state.cipher
    seed_connection(session, cipher, expires_at=utcnow() + timedelta(hours=1))

    manager = CorosTokenManager(settings, cipher, oauth)

    assert manager.ensure_valid_token(session) == "access-1"
    assert fake_coros.requests == []


def test_expired_token_is_refreshed(app, session, settings, oauth, fake_coros) -> None:
    cipher = app.state.cipher
    repo = seed_connection(session, cipher, expires_at=utcnow() - timedelta(minutes=1))

    manager = CorosTokenManager(settings, cipher, oauth)
    assert manager.ensure_valid_token(session) == "access-2"

    row = repo.get()
    tokens = cipher.decrypt_json(row.encrypted_tokens)
    assert tokens["access_token"] == "access-2"
    assert tokens["refresh_token"] == "refresh-2"


def test_rejected_refresh_requires_reauth(app, session, settings, oauth, fake_coros) -> None:
    cipher = app.state.cipher
    repo = seed_connection(session, cipher, expires_at=utcnow() - timedelta(minutes=1))
    fake_coros.reject_refresh = True

    manager = CorosTokenManager(settings, cipher, oauth)
    with pytest.raises(CorosOAuthError):
        manager.ensure_valid_token(session)

    assert repo.get().needs_reauth is True


def test_missing_refresh_token_requires_reauth(app, session, settings, oauth) -> None:
    cipher = app.state.cipher
    repo = seed_connection(
        session,
        cipher,
        expires_at=utcnow() - timedelta(minutes=1),
        refresh_token=None,
    )

    manager = CorosTokenManager(settings, cipher, oauth)
    with pytest.raises(CorosNotConnectedError):
        manager.ensure_valid_token(session)

    assert repo.get().needs_reauth is True
