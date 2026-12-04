from __future__ import annotations

from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from ..config import Settings
from ..deps import get_app_settings, get_db
from ..models import AuthSession
from .cookies import token_from_request
from .nopass import NopassOtpProvider
from .service import AuthService


def get_auth_service(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_app_settings),
) -> AuthService:
    return AuthService(db, settings, NopassOtpProvider(settings))


def require_auth(
    request: Request,
    service: AuthService = Depends(get_auth_service),
) -> AuthSession | None:
    if request.url.path in ("/integrations/coros/callback", "/integrations/coros/authorize"):
        return None
    row = service.current_session(token_from_request(request))
    if row is None:
        raise HTTPException(status_code=401, detail="Sesión requerida.")
    return row
