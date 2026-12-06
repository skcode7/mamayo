from __future__ import annotations

from datetime import date

from pydantic import BaseModel

from ..models import ScheduledWorkout, TrainingPlan


class TrainingPlanRead(BaseModel):
    id: int
    external_id: str
    name: str
    status: str | None
    plan_type: str | None
    record_role: str | None
    editable: bool
    overview: str | None
    start_date: date | None
    end_date: date | None
    weeks: int | None
    frequency: float | None
    score: float | None
    days_count: int
    workouts_count: int
    rest_days: int

    @classmethod
    def from_row(cls, row: TrainingPlan) -> TrainingPlanRead:
        return cls(**{field: getattr(row, field) for field in cls.model_fields})


class PlanList(BaseModel):
    items: list[TrainingPlanRead]
    total: int
    limit: int
    offset: int


class ScheduledWorkoutRead(BaseModel):
    id: int
    date: date
    name: str
    plan_external_id: str | None
    id_in_plan: int | None
    sport_type: int | None
    status: str | None
    score: float | None
    estimated_seconds: int | None
    structure: dict | None

    @classmethod
    def from_row(cls, row: ScheduledWorkout) -> ScheduledWorkoutRead:
        return cls(**{field: getattr(row, field) for field in cls.model_fields})


class ScheduleList(BaseModel):
    items: list[ScheduledWorkoutRead]
    total: int
    limit: int
    offset: int
