from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..deps import get_db
from .deps import get_workout_suggestion_service
from .schemas import (
    SuggestionCreate,
    SuggestionLatestRead,
    WorkoutSuggestionRead,
)
from .service import (
    SuggestionConflictError,
    SuggestionNotFoundError,
    SuggestionProviderError,
    SuggestionUnavailableError,
    WorkoutSuggestionService,
)

router = APIRouter(prefix="/workouts", tags=["workouts"])


@router.post("/suggestions", response_model=WorkoutSuggestionRead, status_code=201)
def generate_suggestion(
    payload: SuggestionCreate | None = None,
    service: WorkoutSuggestionService = Depends(get_workout_suggestion_service),
) -> WorkoutSuggestionRead:
    try:
        return service.generate(payload.target_date if payload else None)
    except SuggestionConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except SuggestionUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except SuggestionProviderError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@router.get("/suggestions", response_model=SuggestionLatestRead)
def latest_suggestion(
    target_date: date | None = Query(None, alias="date"),
    service: WorkoutSuggestionService = Depends(get_workout_suggestion_service),
) -> SuggestionLatestRead:
    return SuggestionLatestRead(suggestion=service.latest(target_date))


@router.post(
    "/suggestions/{suggestion_id}/approve",
    response_model=WorkoutSuggestionRead,
)
def approve_suggestion(
    suggestion_id: int,
    service: WorkoutSuggestionService = Depends(get_workout_suggestion_service),
) -> WorkoutSuggestionRead:
    try:
        return service.approve(suggestion_id)
    except SuggestionNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except SuggestionConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post(
    "/suggestions/{suggestion_id}/dismiss",
    response_model=WorkoutSuggestionRead,
)
def dismiss_suggestion(
    suggestion_id: int,
    service: WorkoutSuggestionService = Depends(get_workout_suggestion_service),
) -> WorkoutSuggestionRead:
    try:
        return service.dismiss(suggestion_id)
    except SuggestionNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except SuggestionConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
