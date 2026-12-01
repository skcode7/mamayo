from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..deps import get_db
from .schemas import WeeklyGoalRead, WeeklyGoalUpdate
from .service import WeeklyGoalService

router = APIRouter(prefix="/goals", tags=["goals"])


@router.get("/weekly-running", response_model=WeeklyGoalRead)
def get_weekly_running_goal(db: Session = Depends(get_db)) -> WeeklyGoalRead:
    return WeeklyGoalService(db).progress()


@router.put("/weekly-running", response_model=WeeklyGoalRead)
def set_weekly_running_goal(
    payload: WeeklyGoalUpdate, db: Session = Depends(get_db)
) -> WeeklyGoalRead:
    return WeeklyGoalService(db).set_target(payload.target_distance_meters)
