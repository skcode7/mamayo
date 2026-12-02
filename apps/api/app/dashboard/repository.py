from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta

from sqlalchemy import and_, case, func, or_, select
from sqlalchemy.orm import Session

from ..models import Activity, Competition, HealthDaily, ScheduledWorkout, TrainingPlan


@dataclass(frozen=True)
class ActivityAggregates:
    count: int
    distance_meters: int
    duration_seconds: int
    avg_hr: float | None
    pace_duration_seconds: int
    pace_distance_meters: int


@dataclass(frozen=True)
class HealthAggregates:
    hrv_avg_ms: float | None
    resting_hr: float | None
    sleep_total_minutes: float | None
    recovery_pct: float | None
    stress_avg: float | None


class DashboardRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def activity_aggregates(
        self, start: date, end: date
    ) -> ActivityAggregates:
        duration_with_distance = func.sum(
            case(
                (
                    and_(
                        Activity.distance_meters > 0,
                        Activity.duration_seconds.is_not(None),
                    ),
                    Activity.duration_seconds,
                ),
                else_=0,
            )
        )
        distance_with_duration = func.sum(
            case(
                (
                    and_(
                        Activity.distance_meters > 0,
                        Activity.duration_seconds.is_not(None),
                    ),
                    Activity.distance_meters,
                ),
                else_=0,
            )
        )
        row = self.session.execute(
            select(
                func.count(Activity.id),
                func.coalesce(func.sum(Activity.distance_meters), 0),
                func.coalesce(func.sum(Activity.duration_seconds), 0),
                func.avg(Activity.avg_hr),
                duration_with_distance,
                distance_with_duration,
            ).where(*self._activity_filters(start, end))
        ).one()
        return ActivityAggregates(
            count=int(row[0] or 0),
            distance_meters=int(row[1] or 0),
            duration_seconds=int(row[2] or 0),
            avg_hr=float(row[3]) if row[3] is not None else None,
            pace_duration_seconds=int(row[4] or 0),
            pace_distance_meters=int(row[5] or 0),
        )

    def activities_by_sport(
        self, start: date, end: date
    ) -> list[tuple[int, str, int, int, int]]:
        distance = func.coalesce(func.sum(Activity.distance_meters), 0)
        rows = self.session.execute(
            select(
                Activity.sport_type,
                Activity.sport_name,
                func.count(Activity.id),
                distance,
                func.coalesce(func.sum(Activity.duration_seconds), 0),
            )
            .where(*self._activity_filters(start, end))
            .group_by(Activity.sport_type, Activity.sport_name)
            .order_by(distance.desc(), Activity.sport_type.asc())
        ).all()
        return [
            (int(row[0]), str(row[1]), int(row[2]), int(row[3]), int(row[4]))
            for row in rows
        ]

    def recent_activities(self, limit: int = 5) -> list[Activity]:
        rows = self.session.scalars(
            select(Activity)
            .where(Activity.started_at.is_not(None))
            .order_by(Activity.started_at.desc(), Activity.id.desc())
            .limit(limit)
        ).all()
        return list(rows)

    def latest_health(self, start: date, end: date) -> HealthDaily | None:
        return self.session.scalar(
            select(HealthDaily)
            .where(HealthDaily.date >= start, HealthDaily.date <= end)
            .order_by(HealthDaily.date.desc())
            .limit(1)
        )

    def health_averages(self, start: date, end: date) -> HealthAggregates:
        row = self.session.execute(
            select(
                func.avg(HealthDaily.hrv_avg_ms),
                func.avg(HealthDaily.resting_hr),
                func.avg(HealthDaily.sleep_total_minutes),
                func.avg(HealthDaily.recovery_pct),
                func.avg(HealthDaily.stress_avg),
            ).where(HealthDaily.date >= start, HealthDaily.date <= end)
        ).one()
        return HealthAggregates(
            hrv_avg_ms=float(row[0]) if row[0] is not None else None,
            resting_hr=float(row[1]) if row[1] is not None else None,
            sleep_total_minutes=float(row[2]) if row[2] is not None else None,
            recovery_pct=float(row[3]) if row[3] is not None else None,
            stress_avg=float(row[4]) if row[4] is not None else None,
        )

    def active_plan(self) -> TrainingPlan | None:
        return self.session.scalar(
            select(TrainingPlan)
            .where(func.lower(TrainingPlan.status) == "in progress")
            .order_by(
                TrainingPlan.start_date.desc().nullslast(), TrainingPlan.id.desc()
            )
            .limit(1)
        )

    def upcoming_workouts(
        self, day: date, limit: int = 5
    ) -> list[ScheduledWorkout]:
        rows = self.session.scalars(
            select(ScheduledWorkout)
            .where(
                ScheduledWorkout.date >= day,
                or_(
                    ScheduledWorkout.status.is_(None),
                    ScheduledWorkout.status != "Completed",
                ),
            )
            .order_by(ScheduledWorkout.date.asc(), ScheduledWorkout.id.asc())
            .limit(limit)
        ).all()
        return list(rows)

    def recent_competitions(self, limit: int = 3) -> list[Competition]:
        rows = self.session.scalars(
            select(Competition)
            .order_by(Competition.date.desc(), Competition.id.desc())
            .limit(limit)
        ).all()
        return list(rows)

    @staticmethod
    def _activity_filters(start: date, end: date) -> list:
        return [
            Activity.started_at
            >= datetime.combine(start, time.min, tzinfo=UTC),
            Activity.started_at
            < datetime.combine(end + timedelta(days=1), time.min, tzinfo=UTC),
        ]
