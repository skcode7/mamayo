from __future__ import annotations

from collections.abc import Generator

from fastapi import Request
from sqlalchemy.orm import Session

from .config import Settings
from .coros.oauth import CorosOAuthService
from .crypto import TokenCipher


def get_db(request: Request) -> Generator[Session, None, None]:
    session = request.app.state.session_factory()
    try:
        yield session
    finally:
        session.close()


def get_app_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_cipher(request: Request) -> TokenCipher:
    return request.app.state.cipher


def get_oauth_service(request: Request) -> Generator[CorosOAuthService, None, None]:
    service = CorosOAuthService(request.app.state.settings)
    try:
        yield service
    finally:
        service.close()
