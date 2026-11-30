from __future__ import annotations

from fastapi import Depends
from sqlalchemy.orm import Session

from ..config import Settings
from ..coros.oauth import CorosOAuthService
from ..coros.tokens import CorosTokenManager
from ..crypto import TokenCipher
from ..deps import get_app_settings, get_cipher, get_db, get_oauth_service
from .coros import CorosHealthDataSource
from .sync import HealthSyncService


def get_health_sync_service(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_app_settings),
    cipher: TokenCipher = Depends(get_cipher),
    oauth: CorosOAuthService = Depends(get_oauth_service),
) -> HealthSyncService:
    token_manager = CorosTokenManager(settings, cipher, oauth)
    data_source = CorosHealthDataSource(settings, token_manager, db)
    return HealthSyncService(db, settings, data_source)
