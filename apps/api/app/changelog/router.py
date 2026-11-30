from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..deps import get_db
from .deps import get_changelog_service
from .repository import ChangelogRepository
from .schemas import (
    ChangelogEventList,
    ChangelogEventRead,
    CheckSummaryRead,
    SourceWatchList,
    SourceWatchRead,
)
from .service import ChangelogService

router = APIRouter(
    prefix="/integrations/coros/changelog", tags=["changelog"]
)


@router.post("/check", response_model=CheckSummaryRead)
def check_changelog(
    service: ChangelogService = Depends(get_changelog_service),
) -> CheckSummaryRead:
    return CheckSummaryRead.model_validate(service.check(), from_attributes=True)


@router.get("/events", response_model=ChangelogEventList)
def list_events(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
) -> ChangelogEventList:
    rows, total = ChangelogRepository(db).list_events(limit=limit, offset=offset)
    return ChangelogEventList(
        items=[ChangelogEventRead.from_row(row) for row in rows],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/status", response_model=SourceWatchList)
def watch_status(db: Session = Depends(get_db)) -> SourceWatchList:
    rows = ChangelogRepository(db).list_watches()
    return SourceWatchList(
        items=[SourceWatchRead.from_row(row) for row in rows],
        total=len(rows),
    )
