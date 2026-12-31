"""Correspondencia entre una actividad ejecutada y un workout planificado."""

from __future__ import annotations

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Activity, ScheduledWorkout
from ..profile.repository import UserProfileRepository
from ..time import DEFAULT_TIMEZONE, local_date

# sportType del plan -> sport_type de las actividades reconocidas por la app.
ACTIVITY_SPORTS_BY_PLANNED = {
    1: (100, 102, 103, 104, 105),
    2: tuple(range(200, 210)),
    4: (4, 402),
    5: (101,),
    400: (400,),
}
PLANNED_SPORT_BY_ACTIVITY = {
    activity_type: planned_type
    for planned_type, activity_types in ACTIVITY_SPORTS_BY_PLANNED.items()
    for activity_type in activity_types
}


def planned_sport_type(sport_type: int | None) -> int | None:
    return PLANNED_SPORT_BY_ACTIVITY.get(sport_type or -1)


def canonical_sport_type(sport_type: int | None) -> int | None:
    """Return the canonical plan sport for either plan or activity codes."""
    if sport_type is None:
        return None
    if sport_type in ACTIVITY_SPORTS_BY_PLANNED:
        return sport_type
    return planned_sport_type(sport_type)


def planned_sport_codes(sport_type: int | None) -> tuple[int, ...]:
    """Return plan/activity aliases that represent the same known sport."""
    canonical = canonical_sport_type(sport_type)
    if canonical is None:
        return (sport_type,) if sport_type is not None else ()
    return tuple(
        dict.fromkeys((canonical, *ACTIVITY_SPORTS_BY_PLANNED[canonical]))
    )


def activity_local_date(session: Session, activity: Activity) -> date | None:
    if activity.started_at is None:
        return None
    profile = UserProfileRepository(session).get()
    timezone = profile.timezone if profile else DEFAULT_TIMEZONE
    return local_date(timezone, activity.started_at)


def find_compatible_workout(
    session: Session, activity: Activity
) -> ScheduledWorkout | None:
    """Devuelve el vínculo explícito o la única pareja automática compatible."""

    explicit = session.scalar(
        select(ScheduledWorkout).where(
            ScheduledWorkout.activity_id == activity.id,
            ScheduledWorkout.activity_link_mode == "manual",
        )
    )
    if explicit is not None:
        return explicit
    if activity.deleted_at is not None:
        return None

    planned = planned_sport_type(activity.sport_type)
    if planned is None or activity.started_at is None:
        return None

    profile = UserProfileRepository(session).get()
    timezone = profile.timezone if profile else DEFAULT_TIMEZONE
    day = local_date(timezone, activity.started_at)

    workouts = session.scalars(
        select(ScheduledWorkout).where(
            ScheduledWorkout.date == day,
            ScheduledWorkout.sport_type.in_(planned_sport_codes(planned)),
            ScheduledWorkout.activity_id.is_(None),
            ScheduledWorkout.activity_link_mode.is_(None),
        )
    ).all()
    if len(workouts) != 1:
        return None

    activity_types = ACTIVITY_SPORTS_BY_PLANNED.get(planned, ())
    candidates = session.scalars(
        select(Activity).where(
            Activity.deleted_at.is_(None),
            Activity.sport_type.in_(activity_types),
            Activity.id.not_in(
                select(ScheduledWorkout.activity_id).where(
                    ScheduledWorkout.activity_id.is_not(None)
                )
            ),
        )
    ).all()
    same_day = [
        row
        for row in candidates
        if row.started_at is not None
        and local_date(timezone, row.started_at) == day
    ]
    if len(same_day) != 1 or same_day[0].id != activity.id:
        return None
    return workouts[0]


def find_compatible_activity(
    session: Session, workout: ScheduledWorkout
) -> Activity | None:
    """Devuelve la actividad vinculada o la única actividad de la pareja automática."""

    if workout.activity_id is not None:
        return session.scalar(
            select(Activity).where(
                Activity.id == workout.activity_id,
                Activity.deleted_at.is_(None),
            )
        )
    if workout.activity_link_mode is not None:
        return None

    planned = canonical_sport_type(workout.sport_type)
    activity_types = ACTIVITY_SPORTS_BY_PLANNED.get(planned or -1, ())
    if not activity_types:
        return None

    profile = UserProfileRepository(session).get()
    timezone = profile.timezone if profile else DEFAULT_TIMEZONE
    candidates = session.scalars(
        select(Activity).where(
            Activity.deleted_at.is_(None),
            Activity.sport_type.in_(activity_types),
            Activity.id.not_in(
                select(ScheduledWorkout.activity_id).where(
                    ScheduledWorkout.activity_id.is_not(None)
                )
            ),
        )
    ).all()
    same_day = [
        activity
        for activity in candidates
        if activity.started_at is not None
        and local_date(timezone, activity.started_at) == workout.date
    ]
    matches = [
        activity
        for activity in same_day
        if (matched := find_compatible_workout(session, activity)) is not None
        and matched.id == workout.id
    ]
    return matches[0] if len(matches) == 1 else None
