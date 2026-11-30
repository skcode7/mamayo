from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..deps import get_db
from .schemas import DashboardSummary
from .service import DashboardService

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def dashboard_summary(
    days: int = Query(28, ge=1, le=90),
    db: Session = Depends(get_db),
) -> DashboardSummary:
    return DashboardService(db).summary(days=days)
