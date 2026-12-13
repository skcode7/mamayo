from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, Field

from ..models import Activity, Competition, HealthDaily, ScheduledWorkout, TrainingPlan
from ..goals.schemas import WeeklyGoalRead


class DashboardPeriod(BaseModel):
    from_date: date = Field(serialization_alias="from")
    to_date: date = Field(serialization_alias="to")
    days: int


class ActivitySummary(BaseModel):
    id: int
    sport_type: int
    sport_name: str
    started_at: datetime | None
    distance_meters: int | None
    duration_seconds: int | None
    avg_pace_seconds_per_km: int | None
    avg_hr: int | None

    @classmethod
    def from_row(cls, row: Activity) -> ActivitySummary:
        return cls(
            id=row.id,
            sport_type=row.sport_type,
            sport_name=row.sport_name,
            started_at=row.started_at,
            distance_meters=row.distance_meters,
            duration_seconds=row.duration_seconds,
            avg_pace_seconds_per_km=row.avg_pace_seconds_per_km,
            avg_hr=row.avg_hr,
        )


class SportBreakdown(BaseModel):
    sport_type: int
    sport_name: str
    count: int
    distance_meters: int
    duration_seconds: int


class DashboardActivities(BaseModel):
    count: int
    distance_meters: int
    duration_seconds: int
    avg_pace_seconds_per_km: int | None
    avg_hr: int | None
    by_sport: list[SportBreakdown]
    recent: list[ActivitySummary]


class HealthLatest(BaseModel):
    date: date
    hrv_avg_ms: int | None
    hrv_status: str | None
    resting_hr: int | None
    sleep_total_minutes: int | None
    sleep_score: int | None
    recovery_pct: int | None
    recovery_level: str | None
    stress_avg: int | None

    @classmethod
    def from_row(cls, row: HealthDaily) -> HealthLatest:
        return cls(
            date=row.date,
            hrv_avg_ms=row.hrv_avg_ms,
            hrv_status=row.hrv_status,
            resting_hr=row.resting_hr,
            sleep_total_minutes=row.sleep_total_minutes,
            sleep_score=row.sleep_score,
            recovery_pct=row.recovery_pct,
            recovery_level=row.recovery_level,
            stress_avg=row.stress_avg,
        )


class HealthAverages(BaseModel):
    hrv_avg_ms: int | None
    resting_hr: int | None
    sleep_total_minutes: int | None
    recovery_pct: int | None
    stress_avg: int | None


class DashboardHealth(BaseModel):
    latest: HealthLatest | None
    averages: HealthAverages


class DashboardPlan(BaseModel):
    id: int
    name: str
    status: str | None
    plan_type: str | None
    start_date: date | None
    end_date: date | None
    weeks: int | None

    @classmethod
    def from_row(cls, row: TrainingPlan) -> DashboardPlan:
        return cls(
            id=row.id,
            name=row.name,
            status=row.status,
            plan_type=row.plan_type,
            start_date=row.start_date,
            end_date=row.end_date,
            weeks=row.weeks,
        )


class ScheduledWorkoutSummary(BaseModel):
    id: int
    date: date
    name: str
    sport_type: int | None
    status: str | None
    estimated_seconds: int | None
    origin: str

    @classmethod
    def from_row(cls, row: ScheduledWorkout) -> ScheduledWorkoutSummary:
        return cls(
            id=row.id,
            date=row.date,
            name=row.name,
            sport_type=row.sport_type,
            status=row.status,
            estimated_seconds=row.estimated_seconds,
            origin=row.origin,
        )


class DashboardTraining(BaseModel):
    active_plan: DashboardPlan | None
    upcoming: list[ScheduledWorkoutSummary]


class CompetitionSummary(BaseModel):
    id: int
    date: date
    name: str
    discipline: str | None
    distance_meters: int | None
    official_time_seconds: int | None
    pace_seconds_per_km: int | None

    @classmethod
    def from_row(cls, row: Competition) -> CompetitionSummary:
        return cls(
            id=row.id,
            date=row.date,
            name=row.name,
            discipline=row.discipline,
            distance_meters=row.distance_meters,
            official_time_seconds=row.official_time_seconds,
            pace_seconds_per_km=row.pace_seconds_per_km,
        )


class DashboardCompetitions(BaseModel):
    recent: list[CompetitionSummary]


class DashboardSummary(BaseModel):
    period: DashboardPeriod
    weekly_goal: WeeklyGoalRead
    activities: DashboardActivities
    health: DashboardHealth
    training: DashboardTraining
    competitions: DashboardCompetitions
    generated_at: datetime
