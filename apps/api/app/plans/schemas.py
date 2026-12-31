from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from ..models import ScheduledWorkout, TrainingPlan
from ..session_detail.schemas import SessionSegmentRead
from .matching import canonical_sport_type


class ComparisonMetricRead(BaseModel):
    planned: int | float | None
    actual: int | float | None
    difference: int | float | None


class ComparedActivityRead(BaseModel):
    id: int
    sport_type: int
    sport_name: str
    started_at: datetime | None
    duration_seconds: int | None
    distance_meters: int | None
    avg_pace_seconds_per_km: int | None
    avg_hr: int | None
    calories: int | None
    sets: int | None


class SessionComparisonRead(BaseModel):
    status: Literal["matched", "pending"]
    association_source: Literal["automatic", "manual", "ignored"] | None
    activity: ComparedActivityRead | None
    duration_seconds: ComparisonMetricRead | None
    distance_meters: ComparisonMetricRead | None
    phases: list[SessionSegmentRead]


class LinkActivityRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    activity_id: int = Field(gt=0)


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
    comparison: SessionComparisonRead

    @classmethod
    def from_row(
        cls, row: ScheduledWorkout, comparison: SessionComparisonRead
    ) -> ScheduledWorkoutRead:
        values = {
            field: getattr(row, field)
            for field in cls.model_fields
            if field != "comparison"
        }
        canonical_sport = canonical_sport_type(row.sport_type)
        if canonical_sport is not None:
            values["sport_type"] = canonical_sport
        return cls(**values, comparison=comparison)


class ScheduleList(BaseModel):
    items: list[ScheduledWorkoutRead]
    total: int
    limit: int
    offset: int
