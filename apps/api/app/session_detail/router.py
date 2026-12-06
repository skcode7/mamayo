from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..deps import get_db
from .schemas import SessionDetailRead
from .service import SessionDetailNotFoundError, SessionDetailService

router = APIRouter(tags=["session-detail"])


@router.get(
    "/activities/{activity_id}/session-detail",
    response_model=SessionDetailRead,
)
def get_session_detail(
    activity_id: int,
    db: Session = Depends(get_db),
) -> SessionDetailRead:
    try:
        return SessionDetailService(db).get(activity_id)
    except SessionDetailNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
