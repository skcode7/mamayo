from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import ActivityNote
from ..time import utcnow


class ActivityNoteRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list(self, activity_id: int) -> list[ActivityNote]:
        rows = self.session.scalars(
            select(ActivityNote)
            .where(ActivityNote.activity_id == activity_id)
            .order_by(ActivityNote.created_at.asc(), ActivityNote.id.asc())
        ).all()
        return list(rows)

    def create(
        self, activity_id: int, content: str, kind: str = "intention"
    ) -> ActivityNote:
        row = ActivityNote(activity_id=activity_id, content=content, kind=kind)
        self.session.add(row)
        self.session.commit()
        self.session.refresh(row)
        return row

    def get(self, activity_id: int, note_id: int) -> ActivityNote | None:
        return self.session.scalar(
            select(ActivityNote).where(
                ActivityNote.id == note_id,
                ActivityNote.activity_id == activity_id,
            )
        )

    def update(self, activity_id: int, note_id: int, content: str) -> ActivityNote | None:
        row = self.get(activity_id, note_id)
        if row is None:
            return None
        row.content = content
        row.updated_at = utcnow()
        self.session.commit()
        self.session.refresh(row)
        return row

    def delete(self, activity_id: int, note_id: int) -> bool:
        row = self.get(activity_id, note_id)
        if row is None:
            return False
        self.session.delete(row)
        self.session.commit()
        return True
