from __future__ import annotations

from fastapi import Depends
from sqlalchemy.orm import Session

from ..config import Settings
from ..deps import get_app_settings, get_db
from .service import WorkoutSuggestionService


def get_workout_suggestion_service(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_app_settings),
) -> WorkoutSuggestionService:
    return WorkoutSuggestionService(db, settings)
