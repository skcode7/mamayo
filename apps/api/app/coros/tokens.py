from __future__ import annotations

from datetime import timedelta

from sqlalchemy.orm import Session

from ..config import Settings
from ..crypto import TokenCipher
from ..time import as_utc, utcnow
from .oauth import (
    ClientRegistration,
    CorosOAuthError,
    CorosOAuthService,
    TokenSet,
)
from .repository import ConnectionRepository


class CorosNotConnectedError(CorosOAuthError):
    pass


REFRESH_MARGIN = timedelta(seconds=60)


def token_set_to_dict(tokens: TokenSet) -> dict:
    return {
        "access_token": tokens.access_token,
        "refresh_token": tokens.refresh_token,
        "token_type": tokens.token_type,
        "scope": tokens.scope,
        "expires_at": tokens.expires_at.isoformat(),
        "raw": tokens.raw,
    }


def registration_to_dict(registration: ClientRegistration) -> dict:
    return {
        "client_id": registration.client_id,
        "client_secret": registration.client_secret,
        "token_endpoint_auth_method": registration.token_endpoint_auth_method,
    }


def registration_from_row(row, cipher: TokenCipher) -> ClientRegistration:
    secret = (
        cipher.decrypt_json(row.encrypted_client_secret).get("client_secret")
        if row.encrypted_client_secret
        else None
    )
    return ClientRegistration(
        client_id=row.client_id,
        client_secret=secret,
        token_endpoint_auth_method=row.token_endpoint_auth_method,
    )


class CorosTokenManager:
    def __init__(
        self,
        settings: Settings,
        cipher: TokenCipher,
        oauth: CorosOAuthService,
    ) -> None:
        self.settings = settings
        self.cipher = cipher
        self.oauth = oauth

    def ensure_valid_token(self, session: Session) -> str:
        repo = ConnectionRepository(session)
        row = repo.get_for_update()
        if row is None or not row.encrypted_tokens or row.needs_reauth:
            raise CorosNotConnectedError("COROS no está conectado.")

        tokens = self.cipher.decrypt_json(row.encrypted_tokens)
        expires_at = as_utc(row.expires_at)
        if expires_at is not None and expires_at > utcnow() + REFRESH_MARGIN:
            access_token = tokens.get("access_token")
            if access_token:
                return str(access_token)

        return self._refresh(repo, row, tokens)

    def refresh_now(self, session: Session) -> str:
        repo = ConnectionRepository(session)
        row = repo.get_for_update()
        if row is None or not row.encrypted_tokens:
            raise CorosNotConnectedError("COROS no está conectado.")
        tokens = self.cipher.decrypt_json(row.encrypted_tokens)
        return self._refresh(repo, row, tokens)

    def _refresh(self, repo: ConnectionRepository, row, tokens: dict) -> str:
        refresh_token = tokens.get("refresh_token")
        if not refresh_token:
            repo.mark_needs_reauth()
            raise CorosNotConnectedError(
                "La sesión de COROS no tiene refresh_token; requiere reconexión."
            )

        registration = registration_from_row(row, self.cipher)
        try:
            refreshed = self.oauth.refresh(
                self.oauth.discover(), registration, refresh_token=str(refresh_token)
            )
        except CorosOAuthError:
            repo.mark_needs_reauth()
            raise

        merged = dict(tokens)
        merged.update(token_set_to_dict(refreshed))
        if not refreshed.refresh_token:
            merged["refresh_token"] = refresh_token
        repo.save_tokens(
            encrypted_tokens=self.cipher.encrypt_json(merged),
            expires_at=refreshed.expires_at,
            needs_reauth=False,
        )
        return refreshed.access_token
