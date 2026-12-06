from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..deps import get_db
from ..sports.schemas import SyncRead
from ..sports.sync import SyncError
from .deps import get_health_sync_service
from .repository import HealthRepository
from .schemas import HealthDailyRead, HealthList
from .sync import HealthSyncService

router = APIRouter(tags=["health"])


@router.post("/integrations/coros/sync/health", response_model=SyncRead)
async def sync_health(
    days: int = Query(7, ge=1, le=90),
    service: HealthSyncService = Depends(get_health_sync_service),
) -> SyncRead:
    try:
        run = await service.sync_health(days=days)
    except SyncError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=str(exc),
            headers={"X-Error-Code": exc.code},
        ) from exc
    return SyncRead.from_run(run)


@router.get("/health/daily", response_model=HealthList)
def health_daily(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    from_date: date | None = Query(None, alias="from"),
    to_date: date | None = Query(None, alias="to"),
    db: Session = Depends(get_db),
) -> HealthList:
    rows, total = HealthRepository(db).list_daily(
        limit=limit, offset=offset, from_date=from_date, to_date=to_date
    )
    return HealthList(
        items=[HealthDailyRead.from_row(row) for row in rows],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/health/hrv", response_model=HealthList)
def health_hrv(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    from_date: date | None = Query(None, alias="from"),
    to_date: date | None = Query(None, alias="to"),
    db: Session = Depends(get_db),
) -> HealthList:
    rows, total = HealthRepository(db).list_daily(
        limit=limit,
        offset=offset,
        from_date=from_date,
        to_date=to_date,
        hrv_only=True,
    )
    return HealthList(
        items=[HealthDailyRead.from_row(row) for row in rows],
        total=total,
        limit=limit,
        offset=offset,
    )
