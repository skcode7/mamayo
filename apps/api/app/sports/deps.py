from __future__ import annotations

from fastapi import Depends
from sqlalchemy.orm import Session

from ..config import Settings
from ..coros.oauth import CorosOAuthService
from ..coros.tokens import CorosTokenManager
from ..crypto import TokenCipher
from ..deps import get_app_settings, get_cipher, get_db, get_oauth_service
from ..storage.s3 import S3Storage
from .coros import CorosMCPDataSource
from .sync import SyncService


def get_s3_storage(
    settings: Settings = Depends(get_app_settings),
) -> S3Storage:
    return S3Storage(settings)


def get_sync_service(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_app_settings),
    cipher: TokenCipher = Depends(get_cipher),
    oauth: CorosOAuthService = Depends(get_oauth_service),
    s3: S3Storage = Depends(get_s3_storage),
) -> SyncService:
    token_manager = CorosTokenManager(settings, cipher, oauth)
    data_source = CorosMCPDataSource(settings, token_manager, db)
    return SyncService(db, settings, data_source, s3)
