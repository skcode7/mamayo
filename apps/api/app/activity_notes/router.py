from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..deps import get_db
from ..sports.repository import ActivityRepository
from .repository import ActivityNoteRepository
from .schemas import NoteCreate, NoteList, NoteRead, NoteUpdate

router = APIRouter(tags=["activity-notes"])


def _ensure_activity(db: Session, activity_id: int) -> None:
    if ActivityRepository(db).get(activity_id) is None:
        raise HTTPException(status_code=404, detail="Actividad no encontrada.")


@router.get("/activities/{activity_id}/notes", response_model=NoteList)
def list_notes(activity_id: int, db: Session = Depends(get_db)) -> NoteList:
    _ensure_activity(db, activity_id)
    rows = ActivityNoteRepository(db).list(activity_id)
    return NoteList(
        items=[NoteRead.from_row(row) for row in rows],
        total=len(rows),
    )


@router.post(
    "/activities/{activity_id}/notes", response_model=NoteRead, status_code=201
)
def create_note(
    activity_id: int, payload: NoteCreate, db: Session = Depends(get_db)
) -> NoteRead:
    _ensure_activity(db, activity_id)
    row = ActivityNoteRepository(db).create(
        activity_id, payload.content.strip(), payload.kind
    )
    return NoteRead.from_row(row)


@router.patch(
    "/activities/{activity_id}/notes/{note_id}", response_model=NoteRead
)
def update_note(
    activity_id: int,
    note_id: int,
    payload: NoteUpdate,
    db: Session = Depends(get_db),
) -> NoteRead:
    _ensure_activity(db, activity_id)
    row = ActivityNoteRepository(db).update(
        activity_id, note_id, payload.content.strip()
    )
    if row is None:
        raise HTTPException(status_code=404, detail="Nota no encontrada.")
    return NoteRead.from_row(row)


@router.delete(
    "/activities/{activity_id}/notes/{note_id}", status_code=204
)
def delete_note(
    activity_id: int, note_id: int, db: Session = Depends(get_db)
) -> None:
    _ensure_activity(db, activity_id)
    if not ActivityNoteRepository(db).delete(activity_id, note_id):
        raise HTTPException(status_code=404, detail="Nota no encontrada.")
