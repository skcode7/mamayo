from __future__ import annotations

from datetime import datetime, timedelta

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from ..models import CorosConnection, CorosOAuthState
from ..time import as_utc, utcnow


class StateStore:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, state: str, code_verifier: str, ttl_seconds: int = 600) -> None:
        now = utcnow()
        self.session.add(
            CorosOAuthState(
                state=state,
                code_verifier=code_verifier,
                created_at=now,
                expires_at=now + timedelta(seconds=ttl_seconds),
            )
        )
        self.session.commit()

    def consume(self, state: str) -> str | None:
        row = self.session.scalar(
            select(CorosOAuthState).where(CorosOAuthState.state == state)
        )
        if row is None:
            return None
        now = utcnow()
        expires_at = as_utc(row.expires_at)
        if row.used_at is not None or expires_at is None or expires_at <= now:
            return None
        row.used_at = now
        self.session.commit()
        return row.code_verifier

    def purge_expired(self, now: datetime | None = None) -> int:
        current = now or utcnow()
        result = self.session.execute(
            delete(CorosOAuthState).where(CorosOAuthState.expires_at <= current)
        )
        self.session.commit()
        return int(result.rowcount or 0)


class ConnectionRepository:
    SINGLETON_ID = 1

    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self) -> CorosConnection | None:
        return self.session.get(CorosConnection, self.SINGLETON_ID)

    def get_for_update(self) -> CorosConnection | None:
        return self.session.scalar(
            select(CorosConnection)
            .where(CorosConnection.id == self.SINGLETON_ID)
            .with_for_update()
        )

    def save_client(
        self,
        *,
        client_id: str,
        encrypted_client_secret: str | None,
        token_endpoint_auth_method: str | None,
        account_label: str | None,
    ) -> CorosConnection:
        row = self.get()
        if row is None:
            row = CorosConnection(id=self.SINGLETON_ID, client_id=client_id)
            self.session.add(row)
        row.client_id = client_id
        row.encrypted_client_secret = encrypted_client_secret
        row.token_endpoint_auth_method = token_endpoint_auth_method
        row.account_label = account_label
        row.updated_at = utcnow()
        self.session.commit()
        self.session.refresh(row)
        return row

    def save_tokens(
        self,
        *,
        encrypted_tokens: str,
        expires_at: datetime | None,
        needs_reauth: bool = False,
    ) -> CorosConnection:
        row = self.get()
        if row is None:
            raise RuntimeError("No hay una conexión de COROS registrada.")
        row.encrypted_tokens = encrypted_tokens
        row.expires_at = expires_at
        row.needs_reauth = needs_reauth
        row.updated_at = utcnow()
        self.session.commit()
        self.session.refresh(row)
        return row

    def mark_needs_reauth(self) -> None:
        row = self.get()
        if row is not None:
            row.needs_reauth = True
            row.updated_at = utcnow()
            self.session.commit()

    def delete(self) -> bool:
        row = self.get()
        if row is None:
            return False
        self.session.delete(row)
        self.session.commit()
        return True

    @property
    def has_tokens(self) -> bool:
        row = self.get()
        return bool(row and row.encrypted_tokens)
