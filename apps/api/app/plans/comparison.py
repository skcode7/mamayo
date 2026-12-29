from __future__ import annotations

from sqlalchemy.orm import Session

from ..models import Activity, ScheduledWorkout
from ..session_detail.schemas import SessionSegmentRead
from ..session_detail.segments import build_session_segments
from ..sports.repository import FitMetricsRepository
from .matching import find_compatible_activity
from .schemas import (
    ComparedActivityRead,
    ComparisonMetricRead,
    SessionComparisonRead,
)


def build_session_comparison(
    session: Session, workout: ScheduledWorkout
) -> SessionComparisonRead:
    activity = find_compatible_activity(session, workout)
    activity_summary = (
        ComparedActivityRead(
            id=activity.id,
            sport_type=activity.sport_type,
            sport_name=activity.sport_name,
            started_at=activity.started_at,
            duration_seconds=activity.duration_seconds,
            distance_meters=activity.distance_meters,
            avg_pace_seconds_per_km=activity.avg_pace_seconds_per_km,
            avg_hr=activity.avg_hr,
            calories=activity.calories,
            sets=activity.sets,
        )
        if activity is not None
        else None
    )
    metrics = FitMetricsRepository(session).get(activity.id) if activity else None
    phases = _phase_details(activity, metrics, workout)
    return SessionComparisonRead(
        status="matched" if activity is not None else "pending",
        association_source=_association_source(workout, activity),
        activity=activity_summary,
        duration_seconds=_comparison_metric(
            _planned_duration(workout), activity.duration_seconds if activity else None
        ),
        distance_meters=_comparison_metric(
            _planned_distance(workout), activity.distance_meters if activity else None
        ),
        phases=phases,
    )


def _association_source(
    workout: ScheduledWorkout, activity: Activity | None
) -> str | None:
    if workout.activity_id is not None:
        return "manual"
    if activity is not None:
        return "automatic"
    if workout.activity_link_mode == "ignored":
        return "ignored"
    return None


def _phase_details(
    activity: Activity | None,
    metrics,
    workout: ScheduledWorkout,
) -> list[SessionSegmentRead]:
    structure = workout.structure
    if (
        activity is None
        or not isinstance(structure, dict)
        or not isinstance(structure.get("sections"), list)
        or not structure["sections"]
    ):
        return []
    _, segments = build_session_segments(activity, metrics, workout)
    return [
        SessionSegmentRead(**segment.__dict__)
        for segment in segments
        if segment.kind == "phase"
    ]


def _planned_duration(workout: ScheduledWorkout) -> int | None:
    if workout.estimated_seconds is not None:
        return workout.estimated_seconds
    return _sum_plain_targets(workout.structure, target_type=2)


def _planned_distance(workout: ScheduledWorkout) -> int | None:
    return _sum_plain_targets(workout.structure, target_type=1)


def _sum_plain_targets(
    structure: dict | None, *, target_type: int
) -> int | None:
    if not isinstance(structure, dict):
        return None
    sections = structure.get("sections")
    if not isinstance(sections, list) or not sections:
        return None

    values = []
    for section in sections:
        if (
            not isinstance(section, dict)
            or section.get("intervalGroup")
            or section.get("sets")
            or section.get("targetType") != target_type
        ):
            return None
        value = section.get("targetValue")
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return None
        values.append(value)
    return round(sum(values))


def _comparison_metric(
    planned: int | None, actual: int | None
) -> ComparisonMetricRead | None:
    if planned is None and actual is None:
        return None
    return ComparisonMetricRead(
        planned=planned,
        actual=actual,
        difference=actual - planned if planned is not None and actual is not None else None,
    )
