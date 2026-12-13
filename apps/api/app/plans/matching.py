"""Correspondencia entre una actividad ejecutada y un workout planificado."""

from __future__ import annotations

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Activity, ScheduledWorkout
from ..profile.repository import UserProfileRepository
from ..time import DEFAULT_TIMEZONE, local_date

# sportType del Course JSON de COROS -> sport_type de la actividad ejecutada.
CYCLING_SPORT_TYPES = tuple(range(200, 210))
PLANNED_SPORT_BY_ACTIVITY = {
    100: 1,
    102: 1,
    103: 1,
    104: 1,
    105: 1,
    101: 5,
    200: 2,
    201: 2,
}
PLANNED_SPORT_BY_ACTIVITY.update({code: 2 for code in CYCLING_SPORT_TYPES})


def planned_sport_type(sport_type: int | None) -> int | None:
    return PLANNED_SPORT_BY_ACTIVITY.get(sport_type or -1)


def activity_local_date(session: Session, activity: Activity) -> date | None:
    if activity.started_at is None:
        return None
    profile = UserProfileRepository(session).get()
    timezone = profile.timezone if profile else DEFAULT_TIMEZONE
    return local_date(timezone, activity.started_at)


def find_compatible_workout(
    session: Session, activity: Activity
) -> ScheduledWorkout | None:
    """Devuelve el único workout compatible o None si no hay o hay ambigüedad."""

    planned = planned_sport_type(activity.sport_type)
    if planned is None:
        return None
    day = activity_local_date(session, activity)
    if day is None:
        return None
    rows = session.scalars(
        select(ScheduledWorkout).where(
            ScheduledWorkout.date == day,
            ScheduledWorkout.sport_type == planned,
            ScheduledWorkout.structure.is_not(None),
            ScheduledWorkout.origin != "app",
        )
    ).all()
    rows = [
        row
        for row in rows
        if isinstance(row.structure, dict) and row.structure.get("sections")
    ]
    return rows[0] if len(rows) == 1 else None
