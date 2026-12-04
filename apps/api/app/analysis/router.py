from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from .deps import get_analysis_service
from .schemas import AnalysisCreate, AnalysisRead
from .service import (
    ActivityNotFoundError,
    AnalysisProviderError,
    AnalysisService,
    AnalysisUnavailableError,
)

router = APIRouter(tags=["activity-analysis"])


@router.post(
    "/activities/{activity_id}/analysis",
    response_model=AnalysisRead,
    status_code=201,
)
def generate_analysis(
    activity_id: int,
    payload: AnalysisCreate | None = None,
    service: AnalysisService = Depends(get_analysis_service),
) -> AnalysisRead:
    try:
        row = service.generate(
            activity_id, payload.indication if payload else None
        )
    except ActivityNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except AnalysisUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except AnalysisProviderError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return AnalysisRead.from_row(row)


@router.get("/activities/{activity_id}/analysis", response_model=AnalysisRead)
def latest_analysis(
    activity_id: int,
    service: AnalysisService = Depends(get_analysis_service),
) -> AnalysisRead:
    try:
        row = service.latest(activity_id)
    except ActivityNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    if row is None:
        raise HTTPException(status_code=404, detail="Análisis no encontrado.")
    return AnalysisRead.from_row(row)
