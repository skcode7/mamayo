from __future__ import annotations

from sqlalchemy.orm import Session

from ..exercise_feedback.repository import ExerciseFeedbackRepository
from ..plans.matching import find_compatible_workout
from ..profile.repository import UserProfileRepository
from ..sports.repository import ActivityRepository, FitMetricsRepository
from .heart_rate import build_heart_rate
from .schemas import (
    HeartRateDetailRead,
    SessionDetailRead,
    SessionSegmentRead,
)
from .segments import activity_sport, build_session_segments


class SessionDetailNotFoundError(RuntimeError):
    pass


class SessionDetailService:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, activity_id: int) -> SessionDetailRead:
        activity = ActivityRepository(self.session).get(activity_id)
        if activity is None:
            raise SessionDetailNotFoundError("Actividad no encontrada.")

        metrics = FitMetricsRepository(self.session).get(activity.id)
        planned = find_compatible_workout(self.session, activity)
        source, segments = build_session_segments(activity, metrics, planned)

        feedback = {
            row.exercise_key: row.content
            for row in ExerciseFeedbackRepository(self.session).list(activity.id)
        }
        for segment in segments:
            segment.feedback = feedback.get(segment.key)

        profile = UserProfileRepository(self.session).get()
        heart_rate = build_heart_rate(
            metrics.series if metrics else None,
            profile.max_hr if profile else None,
        )

        return SessionDetailRead(
            activity_id=activity.id,
            sport=activity_sport(activity.sport_type, activity.sport_name),
            source=source,
            segments=[SessionSegmentRead(**segment.__dict__) for segment in segments],
            heart_rate=HeartRateDetailRead(**heart_rate) if heart_rate else None,
        )
