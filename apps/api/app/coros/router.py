from __future__ import annotations

from urllib.parse import urlencode

from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from ..config import Settings
from ..crypto import CryptoError, TokenCipher
from ..deps import get_app_settings, get_cipher, get_db, get_oauth_service
from ..time import as_utc
from .oauth import (
    CorosOAuthError,
    CorosOAuthService,
    DiscoveryError,
    RegistrationUnavailableError,
    generate_state,
    generate_verifier,
)
from .repository import ConnectionRepository, StateStore
from .tokens import registration_from_row, token_set_to_dict

router = APIRouter(prefix="/integrations/coros", tags=["coros"])


def _app_redirect(settings: Settings, **params: str) -> RedirectResponse:
    separator = "&" if "?" in settings.app_base_url else "?"
    url = f"{settings.app_base_url}{separator}{urlencode(params)}"
    return RedirectResponse(url, status_code=302)


def _reason(exc: Exception) -> str:
    if isinstance(exc, RegistrationUnavailableError):
        return "registration"
    if isinstance(exc, DiscoveryError):
        return "discovery"
    return "oauth"


@router.get("/authorize")
def authorize(
    settings: Settings = Depends(get_app_settings),
    cipher: TokenCipher = Depends(get_cipher),
    db: Session = Depends(get_db),
    oauth: CorosOAuthService = Depends(get_oauth_service),
) -> RedirectResponse:
    repo = ConnectionRepository(db)
    try:
        discovery = oauth.discover()
        row = repo.get()
        if row is not None:
            registration = registration_from_row(row, cipher)
        else:
            registration = oauth.register_client(settings.coros_callback_url)
            encrypted_secret = (
                cipher.encrypt_json({"client_secret": registration.client_secret})
                if registration.client_secret
                else None
            )
            repo.save_client(
                client_id=registration.client_id,
                encrypted_client_secret=encrypted_secret,
                token_endpoint_auth_method=registration.token_endpoint_auth_method,
                account_label=oauth.account_label(discovery),
            )

        state = generate_state()
        verifier = generate_verifier()
        StateStore(db).create(state, verifier)
        url = oauth.authorization_url(
            discovery,
            registration,
            state=state,
            verifier=verifier,
            callback_url=settings.coros_callback_url,
        )
        return RedirectResponse(url, status_code=302)
    except CorosOAuthError as exc:
        return _app_redirect(settings, coros="error", reason=_reason(exc))


@router.get("/callback")
def callback(
    request: Request,
    settings: Settings = Depends(get_app_settings),
    cipher: TokenCipher = Depends(get_cipher),
    db: Session = Depends(get_db),
    oauth: CorosOAuthService = Depends(get_oauth_service),
) -> RedirectResponse:
    params = request.query_params
    if params.get("error"):
        return _app_redirect(settings, coros="error", reason="authorization")

    code = params.get("code")
    state = params.get("state")
    if not code or not state:
        return _app_redirect(settings, coros="error", reason="missing")

    verifier = StateStore(db).consume(state)
    if verifier is None:
        return _app_redirect(settings, coros="error", reason="state")

    repo = ConnectionRepository(db)
    row = repo.get()
    if row is None:
        return _app_redirect(settings, coros="error", reason="not_connected")

    try:
        registration = registration_from_row(row, cipher)
        discovery = oauth.discover()
        tokens = oauth.exchange_code(
            discovery,
            registration,
            code=code,
            verifier=verifier,
            callback_url=settings.coros_callback_url,
        )
    except (CorosOAuthError, CryptoError):
        return _app_redirect(settings, coros="error", reason="exchange")

    repo.save_tokens(
        encrypted_tokens=cipher.encrypt_json(token_set_to_dict(tokens)),
        expires_at=tokens.expires_at,
        needs_reauth=False,
    )
    return _app_redirect(settings, coros="connected")


@router.get("/status")
def status(db: Session = Depends(get_db)) -> dict:
    row = ConnectionRepository(db).get()
    if row is None:
        return {
            "connected": False,
            "needs_reauth": False,
            "expires_at": None,
            "account_label": None,
        }
    expires_at = as_utc(row.expires_at)
    return {
        "connected": bool(row.encrypted_tokens) and not row.needs_reauth,
        "needs_reauth": row.needs_reauth,
        "expires_at": expires_at.isoformat() if expires_at else None,
        "account_label": row.account_label,
    }


@router.delete("")
def disconnect(db: Session = Depends(get_db)) -> dict:
    ConnectionRepository(db).delete()
    return {"connected": False}
