from __future__ import annotations

from datetime import timedelta

from app.coros.repository import ConnectionRepository, StateStore
from app.time import utcnow


def test_state_is_single_use(session) -> None:
    store = StateStore(session)
    store.create("state-1", "verifier-1")

    assert store.consume("state-1") == "verifier-1"
    assert store.consume("state-1") is None


def test_expired_state_is_rejected(session) -> None:
    store = StateStore(session)
    store.create("state-2", "verifier-2", ttl_seconds=-1)

    assert store.consume("state-2") is None


def test_connection_is_singleton_and_deletable(session) -> None:
    repo = ConnectionRepository(session)

    repo.save_client(
        client_id="client-1",
        encrypted_client_secret=None,
        token_endpoint_auth_method="none",
        account_label="mcpus.coros.com",
    )
    repo.save_client(
        client_id="client-2",
        encrypted_client_secret=None,
        token_endpoint_auth_method="none",
        account_label="mcpus.coros.com",
    )

    row = repo.get()
    assert row is not None
    assert row.id == 1
    assert row.client_id == "client-2"

    repo.save_tokens(
        encrypted_tokens="ciphertext",
        expires_at=utcnow() + timedelta(hours=1),
    )
    assert repo.has_tokens is True

    assert repo.delete() is True
    assert repo.get() is None
    assert repo.delete() is False
