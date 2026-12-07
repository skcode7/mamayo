from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy.orm import Session

from ..profile.repository import UserProfileRepository
from ..time import DEFAULT_TIMEZONE, local_date, utcnow
from .repository import WeeklyGoalRepository
from .schemas import WeekProgress, WeeklyGoalRead


def week_start(day: date) -> date:
    return day - timedelta(days=day.weekday())


def local_today(session: Session) -> date:
    profile = UserProfileRepository(session).get()
    timezone = profile.timezone if profile else DEFAULT_TIMEZONE
    return local_date(timezone, utcnow())


class WeeklyGoalService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.repository = WeeklyGoalRepository(session)

    def progress(self, today: date | None = None) -> WeeklyGoalRead:
        current_start = week_start(today or local_today(self.session))
        previous_start = current_start - timedelta(days=7)
        active = self.repository.get_active(current_start)
        current_distance = self.repository.running_distance(
            current_start, current_start + timedelta(days=6)
        )
        previous_distance = self.repository.running_distance(
            previous_start, previous_start + timedelta(days=6)
        )
        return WeeklyGoalRead(
            target_distance_meters=(
                active.target_distance_meters if active is not None else None
            ),
            current_week=WeekProgress(
                from_date=current_start,
                to_date=current_start + timedelta(days=6),
                distance_meters=current_distance,
            ),
            previous_week=WeekProgress(
                from_date=previous_start,
                to_date=previous_start + timedelta(days=6),
                distance_meters=previous_distance,
            ),
            updated_at=active.updated_at if active is not None else None,
        )

    def set_target(
        self, target_distance_meters: int, today: date | None = None
    ) -> WeeklyGoalRead:
        self.repository.upsert(
            week_start(today or local_today(self.session)), target_distance_meters
        )
        return self.progress(today)
