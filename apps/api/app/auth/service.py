from __future__ import annotations

import hashlib
import re
import secrets
from datetime import timedelta

from sqlalchemy.orm import Session

from ..config import Settings
from ..models import AuthSession
from ..time import as_utc, utcnow
from .base import OtpProvider, OtpProviderError
from .repository import (
    AuthConfigRepository,
    AuthSessionRepository,
    AuthThrottleRepository,
)

EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
TOUCH_INTERVAL = timedelta(hours=1)


class AuthError(RuntimeError):
    pass


class SetupRequiredError(AuthError):
    pass


class SetupClosedError(AuthError):
    pass


class SetupForbiddenError(AuthError):
    pass


class InvalidEmailError(AuthError):
    pass


class InvalidCodeError(AuthError):
    pass


class RateLimitedError(AuthError):
    pass


class ProviderUnavailableError(AuthError):
    pass


def _hash(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


class AuthService:
    def __init__(
        self,
        session: Session,
        settings: Settings,
        provider: OtpProvider,
    ) -> None:
        self.session = session
        self.settings = settings
        self.provider = provider
        self.config = AuthConfigRepository(session)
        self.sessions = AuthSessionRepository(session)
        self.throttle = AuthThrottleRepository(session)

    def configured_email(self) -> str | None:
        if self.settings.auth_email:
            return self.settings.auth_email.strip().lower()
        row = self.config.get()
        return row.owner_email if row is not None else None

    def status(self, token: str | None) -> dict:
        current = self.current_session(token)
        return {
            "setup_required": self.configured_email() is None,
            "authenticated": current is not None,
            "expires_at": as_utc(current.expires_at) if current is not None else None,
        }

    async def setup(self, email: str, setup_token: str, ip: str) -> None:
        if self.configured_email() is not None:
            raise SetupClosedError("El dueño ya está configurado.")
        expected = self.settings.auth_setup_token
        if not expected or not secrets.compare_digest(setup_token, expected):
            raise SetupForbiddenError("Token de configuración inválido.")
        normalized = email.strip().lower()
        if not EMAIL.match(normalized):
            raise InvalidEmailError("El email no es válido.")
        self.config.save_owner(normalized)
        await self.request_code(ip)

    async def request_code(self, ip: str) -> None:
        email = self.configured_email()
        if email is None:
            raise SetupRequiredError("Configura el email del dueño.")
        key = f"request:{_hash(email)}:{_hash(ip)}"
        if not self.throttle.hit(key, limit=3, window_seconds=600):
            raise RateLimitedError("Demasiadas solicitudes. Espera unos minutos.")
        try:
            await self.provider.request_code(email)
        except OtpProviderError as exc:
            raise ProviderUnavailableError(str(exc)) from exc

    async def verify(
        self, code: int, ip: str, user_agent: str | None
    ) -> tuple[str, AuthSession]:
        email = self.configured_email()
        if email is None:
            raise SetupRequiredError("Configura el email del dueño.")
        key = f"validate:{_hash(email)}:{_hash(ip)}"
        if not self.throttle.hit(key, limit=5, window_seconds=600):
            raise RateLimitedError("Demasiados intentos. Espera unos minutos.")
        try:
            valid = await self.provider.validate_code(email, code)
        except OtpProviderError as exc:
            raise ProviderUnavailableError(str(exc)) from exc
        if not valid:
            raise InvalidCodeError("Código inválido o vencido.")
        self.throttle.reset(key)
        token = secrets.token_urlsafe(32)
        token_hash = _hash(token)
        expires_at = utcnow() + timedelta(days=self.settings.auth_session_days)
        row = self.sessions.create(
            token_hash=token_hash,
            expires_at=expires_at,
            user_agent=user_agent,
            ip_hash=_hash(ip),
        )
        return token, row

    def current_session(self, token: str | None) -> AuthSession | None:
        if not token:
            return None
        now = utcnow()
        row = self.sessions.get_active(_hash(token), now)
        if row is None:
            return None
        last_seen = as_utc(row.last_seen_at)
        if last_seen is None or last_seen < now - TOUCH_INTERVAL:
            self.sessions.touch(row, now)
        return row

    def logout(self, token: str | None) -> None:
        if token:
            self.sessions.revoke(_hash(token))
