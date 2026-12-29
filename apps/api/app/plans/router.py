from __future__ import annotations

from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..deps import get_db
from ..sports.schemas import SyncRead
from ..sports.sync import SyncError
from .comparison import build_session_comparison
from .deps import get_plan_sync_service
from .linking import (
    ActivityLinkConflictError,
    ActivityNotFoundError,
    IncompatibleActivityError,
    ScheduleActivityLinkService,
    ScheduleNotFoundError,
)
from .repository import PlanRepository, ScheduleRepository
from .schemas import (
    LinkActivityRequest,
    PlanList,
    ScheduleList,
    ScheduledWorkoutRead,
    TrainingPlanRead,
)
from .sync import PlanSyncService

router = APIRouter(tags=["plans"])


@router.post("/integrations/coros/sync/plans", response_model=SyncRead)
async def sync_plans(
    from_date: date | None = Query(None, alias="from"),
    to_date: date | None = Query(None, alias="to"),
    service: PlanSyncService = Depends(get_plan_sync_service),
) -> SyncRead:
    start = from_date or date.today()
    end = to_date or date.today() + timedelta(days=14)
    if end < start:
        raise HTTPException(status_code=422, detail="El rango de fechas es inválido.")
    if (end - start).days > 90:
        raise HTTPException(status_code=422, detail="El rango máximo es de 90 días.")
    try:
        run = await service.sync_plans(start_date=start, end_date=end)
    except SyncError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=str(exc),
            headers={"X-Error-Code": exc.code},
        ) from exc
    return SyncRead.from_run(run)


@router.get("/training-plans", response_model=PlanList)
def list_plans(
    status: str | None = Query(None),
    plan_type: str | None = Query(None),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
) -> PlanList:
    rows, total = PlanRepository(db).list(
        limit=limit, offset=offset, status=status, plan_type=plan_type
    )
    return PlanList(
        items=[TrainingPlanRead.from_row(row) for row in rows],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/training-schedule", response_model=ScheduleList)
def list_schedule(
    from_date: date | None = Query(None, alias="from"),
    to_date: date | None = Query(None, alias="to"),
    sport_type: int | None = Query(None),
    limit: int = Query(100, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
) -> ScheduleList:
    rows, total = ScheduleRepository(db).list(
        limit=limit,
        offset=offset,
        from_date=from_date,
        to_date=to_date,
        sport_type=sport_type,
    )
    return ScheduleList(
        items=[
            ScheduledWorkoutRead.from_row(
                row, build_session_comparison(db, row)
            )
            for row in rows
        ],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.put(
    "/training-schedule/{scheduled_workout_id}/activity",
    response_model=ScheduledWorkoutRead,
)
def link_schedule_activity(
    scheduled_workout_id: int,
    payload: LinkActivityRequest,
    db: Session = Depends(get_db),
) -> ScheduledWorkoutRead:
    try:
        workout = ScheduleActivityLinkService(db).link(
            scheduled_workout_id, payload.activity_id
        )
    except ScheduleNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ActivityNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except IncompatibleActivityError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except ActivityLinkConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return ScheduledWorkoutRead.from_row(
        workout, build_session_comparison(db, workout)
    )


@router.delete(
    "/training-schedule/{scheduled_workout_id}/activity",
    response_model=ScheduledWorkoutRead,
)
def unlink_schedule_activity(
    scheduled_workout_id: int, db: Session = Depends(get_db)
) -> ScheduledWorkoutRead:
    try:
        workout = ScheduleActivityLinkService(db).unlink(scheduled_workout_id)
    except ScheduleNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return ScheduledWorkoutRead.from_row(
        workout, build_session_comparison(db, workout)
    )
