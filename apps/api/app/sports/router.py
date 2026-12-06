from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..deps import get_db
from ..storage.s3 import S3NotConfigured, S3Storage
from .deps import get_s3_storage, get_sync_service
from .repository import ActivityRepository, FitMetricsRepository
from .schemas import (
    ActivityList,
    ActivityRead,
    ActivityUpdate,
    FitMetricsRead,
    FitUrlRead,
    SyncRead,
)
from .sync import SyncError, SyncService

router = APIRouter(tags=["activities"])


@router.post("/integrations/coros/sync", response_model=SyncRead)
async def sync_activities(
    days: int = Query(7, ge=1, le=90),
    include_fit: bool = Query(True),
    service: SyncService = Depends(get_sync_service),
) -> SyncRead:
    try:
        run = await service.sync_activities(days=days, include_fit=include_fit)
    except SyncError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=str(exc),
            headers={"X-Error-Code": exc.code},
        ) from exc
    return SyncRead.from_run(run)


@router.get("/activities", response_model=ActivityList)
def list_activities(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    from_date: date | None = Query(None, alias="from"),
    to_date: date | None = Query(None, alias="to"),
    sport_type: int | None = Query(None),
    db: Session = Depends(get_db),
) -> ActivityList:
    rows, total = ActivityRepository(db).list(
        limit=limit,
        offset=offset,
        from_date=from_date,
        to_date=to_date,
        sport_type=sport_type,
    )
    return ActivityList(
        items=[ActivityRead.from_activity(row) for row in rows],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/activities/{activity_id}", response_model=ActivityRead)
def get_activity(
    activity_id: int, db: Session = Depends(get_db)
) -> ActivityRead:
    activity = ActivityRepository(db).get(activity_id)
    if activity is None:
        raise HTTPException(status_code=404, detail="Actividad no encontrada.")
    return ActivityRead.from_activity(activity)


@router.patch("/activities/{activity_id}", response_model=ActivityRead)
def update_activity(
    activity_id: int,
    payload: ActivityUpdate,
    db: Session = Depends(get_db),
) -> ActivityRead:
    values = payload.model_dump(exclude_unset=True)
    if not values:
        raise HTTPException(status_code=422, detail="No hay cambios para aplicar.")
    activity = ActivityRepository(db).update(activity_id, values)
    if activity is None:
        raise HTTPException(status_code=404, detail="Actividad no encontrada.")
    return ActivityRead.from_activity(activity)


@router.delete("/activities/{activity_id}", status_code=204)
def delete_activity(activity_id: int, db: Session = Depends(get_db)) -> None:
    if not ActivityRepository(db).soft_delete(activity_id):
        raise HTTPException(status_code=404, detail="Actividad no encontrada.")


@router.get(
    "/activities/{activity_id}/fit-metrics", response_model=FitMetricsRead
)
def activity_fit_metrics(
    activity_id: int, db: Session = Depends(get_db)
) -> FitMetricsRead:
    if ActivityRepository(db).get(activity_id) is None:
        raise HTTPException(status_code=404, detail="Actividad no encontrada.")
    row = FitMetricsRepository(db).get(activity_id)
    if row is None or row.status != "parsed":
        raise HTTPException(
            status_code=404,
            detail="Métricas FIT no disponibles para esta actividad.",
        )
    return FitMetricsRead.from_row(row)


@router.get("/activities/{activity_id}/fit", response_model=FitUrlRead)
def activity_fit_url(
    activity_id: int,
    db: Session = Depends(get_db),
    s3: S3Storage = Depends(get_s3_storage),
) -> FitUrlRead:
    activity = ActivityRepository(db).get(activity_id)
    if activity is None or activity.file is None:
        raise HTTPException(status_code=404, detail="La actividad no tiene FIT.")
    try:
        url = s3.presigned_url(activity.file.s3_key, expires_in=300)
    except S3NotConfigured as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return FitUrlRead(url=url, expires_in=300)
