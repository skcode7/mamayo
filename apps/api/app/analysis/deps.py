from __future__ import annotations

from fastapi import Depends
from sqlalchemy.orm import Session

from ..config import Settings
from ..deps import get_app_settings, get_db
from .service import AnalysisService


def get_analysis_service(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_app_settings),
) -> AnalysisService:
    return AnalysisService(db, settings)
