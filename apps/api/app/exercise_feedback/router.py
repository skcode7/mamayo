from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from ..analysis.exercises import group_summary, work_groups
from ..deps import get_db
from ..plans.matching import find_compatible_workout
from ..session_detail.segments import build_session_segments
from ..sports.repository import ActivityRepository, FitMetricsRepository
from .repository import ExerciseFeedbackRepository
from .schemas import (
    ExerciseFeedbackList,
    ExerciseFeedbackRead,
    ExerciseFeedbackUpdate,
    SessionExerciseList,
    SessionExerciseRead,
)

router = APIRouter(tags=["exercise-feedback"])


def _ensure_activity(db: Session, activity_id: int) -> None:
    if ActivityRepository(db).get(activity_id) is None:
        raise HTTPException(status_code=404, detail="Actividad no encontrada.")


def _session_groups(db: Session, activity_id: int):
    metrics = FitMetricsRepository(db).get(activity_id)
    if metrics is None or metrics.status != "parsed":
        return []
    return work_groups(metrics.sets)


@router.get(
    "/activities/{activity_id}/exercises", response_model=SessionExerciseList
)
def session_exercises(
    activity_id: int, db: Session = Depends(get_db)
) -> SessionExerciseList:
    _ensure_activity(db, activity_id)
    feedback = {
        row.exercise_key: row.content
        for row in ExerciseFeedbackRepository(db).list(activity_id)
    }
    items = []
    for group in _session_groups(db, activity_id):
        summary = group_summary(group)
        items.append(
            SessionExerciseRead(
                key=group.key,
                label=group.label,
                series=summary["series"],
                repetitions=summary["repetitions"],
                duration_seconds=summary["duration_seconds"],
                weight_min_kg=summary["weight_min_kg"],
                weight_max_kg=summary["weight_max_kg"],
                volume_kg=summary["volume_kg"],
                rest_avg_seconds=summary["rest_avg_seconds"],
                avg_hr=summary["avg_hr"],
                max_hr=summary["max_hr"],
                feedback=feedback.get(group.key),
            )
        )
    return SessionExerciseList(items=items, total=len(items))


@router.get(
    "/activities/{activity_id}/exercise-feedback",
    response_model=ExerciseFeedbackList,
)
def list_exercise_feedback(
    activity_id: int, db: Session = Depends(get_db)
) -> ExerciseFeedbackList:
    _ensure_activity(db, activity_id)
    rows = ExerciseFeedbackRepository(db).list(activity_id)
    return ExerciseFeedbackList(
        items=[ExerciseFeedbackRead.from_row(row) for row in rows],
        total=len(rows),
    )


@router.put(
    "/activities/{activity_id}/exercise-feedback/{exercise_key}",
    response_model=ExerciseFeedbackRead,
    responses={204: {"description": "Retroalimentación borrada."}},
)
def upsert_exercise_feedback(
    activity_id: int,
    exercise_key: str,
    payload: ExerciseFeedbackUpdate,
    db: Session = Depends(get_db),
) -> ExerciseFeedbackRead | Response:
    activity = ActivityRepository(db).get(activity_id)
    if activity is None:
        raise HTTPException(status_code=404, detail="Actividad no encontrada.")
    metrics = FitMetricsRepository(db).get(activity_id)
    planned = find_compatible_workout(db, activity)
    _, segments = build_session_segments(activity, metrics, planned)
    valid_keys = {segment.key for segment in segments}
    if exercise_key not in valid_keys:
        raise HTTPException(
            status_code=404, detail="Segmento no encontrado en la sesión."
        )
    repo = ExerciseFeedbackRepository(db)
    content = payload.content.strip()
    if not content:
        repo.delete(activity_id, exercise_key)
        return Response(status_code=204)
    row = repo.upsert(activity_id, exercise_key, content)
    return ExerciseFeedbackRead.from_row(row)
