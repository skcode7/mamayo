from __future__ import annotations

from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import AuthConfig, AuthSession, AuthThrottle
from ..time import as_utc, utcnow


class AuthConfigRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self) -> AuthConfig | None:
        return self.session.scalar(
            select(AuthConfig).order_by(AuthConfig.id.asc()).limit(1)
        )

    def save_owner(self, email: str) -> AuthConfig:
        row = self.get()
        if row is None:
            row = AuthConfig(owner_email=email, setup_completed_at=utcnow())
            self.session.add(row)
        else:
            row.owner_email = email
            row.setup_completed_at = utcnow()
            row.updated_at = utcnow()
        self.session.commit()
        self.session.refresh(row)
        return row


class AuthSessionRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(
        self,
        *,
        token_hash: str,
        expires_at: datetime,
        user_agent: str | None,
        ip_hash: str | None,
    ) -> AuthSession:
        row = AuthSession(
            token_hash=token_hash,
            expires_at=expires_at,
            user_agent=user_agent,
            ip_hash=ip_hash,
        )
        self.session.add(row)
        self.session.commit()
        self.session.refresh(row)
        return row

    def get_active(self, token_hash: str, now: datetime) -> AuthSession | None:
        return self.session.scalar(
            select(AuthSession).where(
                AuthSession.token_hash == token_hash,
                AuthSession.revoked_at.is_(None),
                AuthSession.expires_at > now,
            )
        )

    def touch(self, row: AuthSession, now: datetime) -> None:
        row.last_seen_at = now
        self.session.commit()

    def revoke(self, token_hash: str) -> bool:
        row = self.session.scalar(
            select(AuthSession).where(AuthSession.token_hash == token_hash)
        )
        if row is None or row.revoked_at is not None:
            return False
        row.revoked_at = utcnow()
        self.session.commit()
        return True


class AuthThrottleRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def hit(self, key: str, *, limit: int, window_seconds: int) -> bool:
        now = utcnow()
        cutoff = now - timedelta(seconds=window_seconds)
        row = self.session.scalar(
            select(AuthThrottle).where(AuthThrottle.key == key)
        )
        if row is None:
            row = AuthThrottle(key=key, window_start=now, count=1)
            self.session.add(row)
        elif (as_utc(row.window_start) or now) <= cutoff:
            row.window_start = now
            row.count = 1
        else:
            row.count += 1
            row.updated_at = now
        self.session.commit()
        return row.count <= limit

    def reset(self, key: str) -> None:
        row = self.session.scalar(
            select(AuthThrottle).where(AuthThrottle.key == key)
        )
        if row is not None:
            self.session.delete(row)
            self.session.commit()
