from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from ..models import ActivityExerciseFeedback


class ExerciseFeedbackUpdate(BaseModel):
    content: str = Field(default="", max_length=2000)


class ExerciseFeedbackRead(BaseModel):
    exercise_key: str
    content: str
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_row(cls, row: ActivityExerciseFeedback) -> ExerciseFeedbackRead:
        return cls(
            exercise_key=row.exercise_key,
            content=row.content,
            created_at=row.created_at,
            updated_at=row.updated_at,
        )


class ExerciseFeedbackList(BaseModel):
    items: list[ExerciseFeedbackRead]
    total: int


class SessionExerciseRead(BaseModel):
    key: str
    label: str
    series: int
    repetitions: list[int | None]
    duration_seconds: list[float | None]
    weight_min_kg: float | None
    weight_max_kg: float | None
    volume_kg: float
    rest_avg_seconds: int | None
    avg_hr: float | None
    max_hr: int | None
    feedback: str | None


class SessionExerciseList(BaseModel):
    items: list[SessionExerciseRead]
    total: int
