from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..models import Activity, ScheduledWorkout
from ..sports.repository import ActivityRepository
from .matching import canonical_sport_type
from .repository import ScheduleRepository


class ScheduleNotFoundError(RuntimeError):
    pass


class ActivityNotFoundError(RuntimeError):
    pass


class IncompatibleActivityError(RuntimeError):
    pass


class ActivityLinkConflictError(RuntimeError):
    pass


class ScheduleActivityLinkService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.schedules = ScheduleRepository(session)
        self.activities = ActivityRepository(session)

    def link(self, workout_id: int, activity_id: int) -> ScheduledWorkout:
        workout = self.schedules.get(workout_id)
        if workout is None:
            raise ScheduleNotFoundError("Sesión planificada no encontrada.")

        activity = self.activities.get(activity_id)
        if activity is None:
            raise ActivityNotFoundError("Actividad no encontrada.")

        if not _sports_compatible(workout, activity):
            raise IncompatibleActivityError(
                "La actividad y la sesión planificada no tienen deportes compatibles."
            )

        existing = self.session.scalar(
            select(ScheduledWorkout).where(
                ScheduledWorkout.activity_id == activity.id,
                ScheduledWorkout.id != workout.id,
            )
        )
        if existing is not None:
            raise ActivityLinkConflictError(
                "La actividad ya está vinculada a otra sesión planificada."
            )

        try:
            linked = self.schedules.set_activity_link(
                workout.id, activity.id, mode="manual"
            )
        except IntegrityError as exc:
            self.session.rollback()
            raise ActivityLinkConflictError(
                "La actividad ya está vinculada a otra sesión planificada."
            ) from exc
        if linked is None:
            raise ScheduleNotFoundError("Sesión planificada no encontrada.")
        return linked

    def unlink(self, workout_id: int) -> ScheduledWorkout:
        workout = self.schedules.set_activity_link(
            workout_id, None, mode="ignored"
        )
        if workout is None:
            raise ScheduleNotFoundError("Sesión planificada no encontrada.")
        return workout


def _sports_compatible(workout: ScheduledWorkout, activity: Activity) -> bool:
    planned = canonical_sport_type(workout.sport_type)
    actual = canonical_sport_type(activity.sport_type)
    if planned is not None and actual is not None:
        return planned == actual
    return activity.sport_type == workout.sport_type
