from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query

from ..coros.tokens import CorosNotConnectedError
from ..sports.coros import McpError
from .deps import get_profile_service
from .schemas import (
    ApplyImportRequest,
    HealthPageRead,
    HistoryRead,
    ImportRead,
    OnboardingRequest,
    ProfileRead,
    ProfileUpdate,
    WeightCreate,
    WeightRead,
)
from .service import (
    OnboardingClosedError,
    ProfileNotFoundError,
    ProfileService,
    ProfileValidationError,
)

router = APIRouter(prefix="/profile", tags=["profile"])


@router.get("", response_model=ProfileRead)
def get_profile(
    service: ProfileService = Depends(get_profile_service),
) -> ProfileRead:
    return service.get()


@router.patch("", response_model=ProfileRead)
def update_profile(
    payload: ProfileUpdate,
    service: ProfileService = Depends(get_profile_service),
) -> ProfileRead:
    try:
        return service.update(payload)
    except ProfileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ProfileValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/import-coros", response_model=ImportRead)
async def import_coros(
    service: ProfileService = Depends(get_profile_service),
) -> ImportRead:
    try:
        return await service.import_coros()
    except CorosNotConnectedError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except McpError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@router.post("/apply-import", response_model=ProfileRead)
def apply_import(
    payload: ApplyImportRequest,
    service: ProfileService = Depends(get_profile_service),
) -> ProfileRead:
    try:
        return service.apply_import(payload)
    except ProfileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/onboarding", response_model=ProfileRead)
async def complete_onboarding(
    payload: OnboardingRequest,
    service: ProfileService = Depends(get_profile_service),
) -> ProfileRead:
    try:
        return await service.onboarding(payload)
    except OnboardingClosedError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ProfileValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/weight", response_model=WeightRead, status_code=201)
def add_weight(
    payload: WeightCreate,
    service: ProfileService = Depends(get_profile_service),
) -> WeightRead:
    return service.add_weight(payload)


@router.get("/weight", response_model=list[WeightRead])
def list_weight(
    service: ProfileService = Depends(get_profile_service),
) -> list[WeightRead]:
    return service.list_weight()


@router.get("/health", response_model=HealthPageRead)
def profile_health(
    offset: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    service: ProfileService = Depends(get_profile_service),
) -> HealthPageRead:
    return service.health_page(offset=offset, limit=limit)


@router.get("/history", response_model=HistoryRead)
def profile_history(
    days: int = Query(90, ge=1, le=365),
    service: ProfileService = Depends(get_profile_service),
) -> HistoryRead:
    return service.history(days)
