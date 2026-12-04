from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import ActivityExerciseFeedback
from ..time import utcnow


class ExerciseFeedbackRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list(self, activity_id: int) -> list[ActivityExerciseFeedback]:
        return list(
            self.session.scalars(
                select(ActivityExerciseFeedback)
                .where(ActivityExerciseFeedback.activity_id == activity_id)
                .order_by(ActivityExerciseFeedback.exercise_key)
            ).all()
        )

    def get(self, activity_id: int, exercise_key: str) -> ActivityExerciseFeedback | None:
        return self.session.scalar(
            select(ActivityExerciseFeedback).where(
                ActivityExerciseFeedback.activity_id == activity_id,
                ActivityExerciseFeedback.exercise_key == exercise_key,
            )
        )

    def upsert(
        self, activity_id: int, exercise_key: str, content: str
    ) -> ActivityExerciseFeedback:
        row = self.get(activity_id, exercise_key)
        if row is None:
            row = ActivityExerciseFeedback(
                activity_id=activity_id,
                exercise_key=exercise_key,
                content=content,
            )
            self.session.add(row)
        else:
            row.content = content
            row.updated_at = utcnow()
        self.session.commit()
        self.session.refresh(row)
        return row

    def delete(self, activity_id: int, exercise_key: str) -> bool:
        row = self.get(activity_id, exercise_key)
        if row is None:
            return False
        self.session.delete(row)
        self.session.commit()
        return True
