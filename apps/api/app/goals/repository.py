from __future__ import annotations

from datetime import UTC, date, datetime, time, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..models import Activity, WeeklyRunningGoal
from ..time import utcnow

RUNNING_SPORT_TYPES = (100, 101, 102, 103, 104, 105)


class WeeklyGoalRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_active(self, day: date) -> WeeklyRunningGoal | None:
        return self.session.scalar(
            select(WeeklyRunningGoal)
            .where(WeeklyRunningGoal.effective_from <= day)
            .order_by(WeeklyRunningGoal.effective_from.desc())
            .limit(1)
        )

    def get_for_week(self, week_start: date) -> WeeklyRunningGoal | None:
        return self.session.scalar(
            select(WeeklyRunningGoal).where(
                WeeklyRunningGoal.effective_from == week_start
            )
        )

    def upsert(self, week_start: date, target_distance_meters: int) -> WeeklyRunningGoal:
        row = self.get_for_week(week_start)
        if row is None:
            row = WeeklyRunningGoal(
                effective_from=week_start,
                target_distance_meters=target_distance_meters,
            )
            self.session.add(row)
        else:
            row.target_distance_meters = target_distance_meters
            row.updated_at = utcnow()
        self.session.commit()
        self.session.refresh(row)
        return row

    def running_distance(self, start: date, end: date) -> int:
        start_at = datetime.combine(start, time.min, tzinfo=UTC)
        end_at = datetime.combine(end + timedelta(days=1), time.min, tzinfo=UTC)
        total = self.session.scalar(
            select(func.coalesce(func.sum(Activity.distance_meters), 0)).where(
                Activity.deleted_at.is_(None),
                Activity.started_at >= start_at,
                Activity.started_at < end_at,
                Activity.sport_type.in_(RUNNING_SPORT_TYPES),
            )
        )
        return int(total or 0)
