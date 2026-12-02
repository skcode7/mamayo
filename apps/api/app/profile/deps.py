from __future__ import annotations

from fastapi import Depends
from sqlalchemy.orm import Session

from ..config import Settings
from ..coros.oauth import CorosOAuthService
from ..coros.tokens import CorosTokenManager
from ..crypto import TokenCipher
from ..deps import get_app_settings, get_cipher, get_db, get_oauth_service
from ..sports.coros import CorosMCPDataSource
from .service import ProfileService


def get_profile_service(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_app_settings),
    cipher: TokenCipher = Depends(get_cipher),
    oauth: CorosOAuthService = Depends(get_oauth_service),
) -> ProfileService:
    token_manager = CorosTokenManager(settings, cipher, oauth)
    data_source = CorosMCPDataSource(settings, token_manager, db)
    return ProfileService(db, settings, data_source)
