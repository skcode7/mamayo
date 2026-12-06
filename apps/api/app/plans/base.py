from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Protocol


@dataclass(frozen=True)
class PlanRecord:
    external_id: str
    name: str
    status: str
    plan_type: str
    record_role: str
    editable: bool
    overview: str | None
    start_date: date | None
    end_date: date | None
    weeks: int | None
    frequency: float | None


@dataclass(frozen=True)
class ScheduleRecord:
    date: date
    name: str
    plan_external_id: str | None
    id_in_plan: int | None
    estimated_seconds: int | None
    sport_type: int | None = None
    structure: dict | None = None


@dataclass(frozen=True)
class PlanCourse:
    date: date
    day_no: int
    name: str
    sport_type: int | None
    status: str | None
    score: float | None
    structure: dict | None = None


@dataclass(frozen=True)
class PlanDetail:
    external_id: str
    name: str
    status: str | None
    plan_type: str | None
    overview: str | None
    start_date: date | None
    end_date: date | None
    weeks: int | None
    editable: bool | None
    score: float | None
    days_count: int
    workouts_count: int
    rest_days: int
    courses: list[PlanCourse] = field(default_factory=list)


@dataclass
class PlanBatch:
    plans: list[PlanRecord]
    sessions: list[ScheduleRecord]
    details: list[PlanDetail]
    raw: dict[str, list[dict]]
    warnings: list[str]


class PlanDataSource(Protocol):
    async def fetch_plans(
        self, start_date: date, end_date: date
    ) -> PlanBatch: ...
