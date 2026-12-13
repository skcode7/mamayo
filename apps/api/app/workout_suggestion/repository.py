from __future__ import annotations

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import WorkoutSuggestion


class WorkoutSuggestionRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, suggestion_id: int) -> WorkoutSuggestion | None:
        return self.session.get(WorkoutSuggestion, suggestion_id)

    def latest(self, target_date: date) -> WorkoutSuggestion | None:
        return self.session.scalar(
            select(WorkoutSuggestion)
            .where(WorkoutSuggestion.target_date == target_date)
            .order_by(WorkoutSuggestion.created_at.desc(), WorkoutSuggestion.id.desc())
            .limit(1)
        )

    def latest_pending(self, target_date: date) -> WorkoutSuggestion | None:
        return self.session.scalar(
            select(WorkoutSuggestion)
            .where(
                WorkoutSuggestion.target_date == target_date,
                WorkoutSuggestion.status == "pending",
            )
            .order_by(WorkoutSuggestion.created_at.desc(), WorkoutSuggestion.id.desc())
            .limit(1)
        )

    def pending_rows(self, target_date: date) -> list[WorkoutSuggestion]:
        return list(
            self.session.scalars(
                select(WorkoutSuggestion).where(
                    WorkoutSuggestion.target_date == target_date,
                    WorkoutSuggestion.status == "pending",
                )
            ).all()
        )
