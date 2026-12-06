"""Contexto de semana, historial y próxima sesión para el análisis."""

from __future__ import annotations

import re
from datetime import UTC, date, datetime, time, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..goals.repository import RUNNING_SPORT_TYPES, WeeklyGoalRepository
from ..goals.service import week_start
from ..models import Activity, ActivityNote
from ..plans.repository import ScheduleRepository
from ..time import utcnow

CYCLING_SPORT_TYPES = tuple(range(200, 210))
SPORT_LABELS = {
    1: "Running",
    2: "Ciclismo",
    4: "Fuerza",
    5: "Trail",
    100: "Running",
    101: "Trail",
    200: "Ciclismo",
    201: "Ciclismo",
    400: "Gym cardio",
    402: "Fuerza",
}
for _code in CYCLING_SPORT_TYPES:
    SPORT_LABELS[_code] = "Ciclismo"
SPORT_LABELS[203] = "Gravel"

QUALITY_MARKERS = ("4x", "interval", "serie", "remate", "progresiv")


def _date_range(start: date, end: date) -> tuple[datetime, datetime]:
    return (
        datetime.combine(start, time.min, tzinfo=UTC),
        datetime.combine(end + timedelta(days=1), time.min, tzinfo=UTC),
    )


def _goal_progress(session: Session, day: date) -> dict:
    repo = WeeklyGoalRepository(session)
    start = week_start(day)
    previous_start = start - timedelta(days=7)
    active = repo.get_active(start)
    target = active.target_distance_meters if active is not None else None
    current = repo.running_distance(start, day)
    previous = repo.running_distance(previous_start, previous_start + timedelta(days=6))
    return {
        "from": start.isoformat(),
        "to": (start + timedelta(days=6)).isoformat(),
        "as_of": day.isoformat(),
        "target_meters": target,
        "current_meters": current,
        "current_km": round(current / 1000, 1),
        "percent": round(current / target * 100) if target else None,
        "previous_meters": previous,
        "previous_km": round(previous / 1000, 1),
    }


def _history(session: Session, start: date, end: date) -> dict:
    start_at, end_at = _date_range(start, end)
    rows = session.scalars(
        select(Activity).where(
            Activity.deleted_at.is_(None),
            Activity.started_at >= start_at,
            Activity.started_at < end_at,
        )
    ).all()
    runs = [row for row in rows if row.sport_type in RUNNING_SPORT_TYPES]
    strength = [
        row
        for row in rows
        if row.sport_type in (4, 402) or "strength" in row.sport_name.lower()
    ]
    gym = [
        row
        for row in rows
        if row.sport_type == 400 or "gym" in row.sport_name.lower()
    ]
    cycling = [
        row
        for row in rows
        if row.sport_type in CYCLING_SPORT_TYPES
        or any(
            marker in row.sport_name.lower()
            for marker in ("cycl", "bike", "gravel")
        )
    ]
    quality = session.execute(
        select(ActivityNote.content, Activity.started_at, Activity.sport_name)
        .join(Activity, Activity.id == ActivityNote.activity_id)
        .where(
            Activity.deleted_at.is_(None),
            Activity.started_at >= start_at,
            Activity.started_at < end_at,
        )
        .order_by(Activity.started_at.desc())
    ).all()
    last_quality = None
    for content, started_at, sport_name in quality:
        lowered = content.lower()
        if any(marker in lowered for marker in QUALITY_MARKERS):
            last_quality = {
                "date": started_at.date().isoformat(),
                "sport_name": sport_name,
                "note": content.splitlines()[0][:120],
            }
            break
    return {
        "from": start.isoformat(),
        "to": end.isoformat(),
        "runs": len(runs),
        "run_km": round(
            sum(row.distance_meters or 0 for row in runs) / 1000, 1
        ),
        "strength": len(strength),
        "gym": len(gym),
        "cycling": len(cycling),
        "last_quality": last_quality,
    }


def _workout_label(sport_type: int | None) -> str:
    return SPORT_LABELS.get(sport_type or -1, f"Deporte {sport_type}")


def _next_workout(session: Session, after: date, *, inclusive: bool) -> dict | None:
    row = ScheduleRepository(session).next_workout(
        after,
        include_same_day=inclusive,
        include_completed=not inclusive,
    )
    if row is None:
        return None
    is_code = bool(re.fullmatch(r"P\d+", row.name or ""))
    return {
        "date": row.date.isoformat(),
        "name": row.name,
        "is_code": is_code,
        "sport": _workout_label(row.sport_type),
        "sport_type": row.sport_type,
        "estimated_seconds": row.estimated_seconds,
        "status": row.status,
    }


def build_analysis_context(session: Session, activity: Activity) -> dict:
    """Contexto histórico (actividad) y actual (recomendación)."""

    today = utcnow().date()
    activity_day = activity.started_at.date() if activity.started_at else today
    activity_week = week_start(activity_day)
    current_week = week_start(today)

    historical_history = _history(
        session,
        activity_day - timedelta(days=14),
        activity_day - timedelta(days=1),
    )
    current_history = _history(
        session,
        today - timedelta(days=6),
        today,
    )
    return {
        "historical": {
            "week_start": activity_week.isoformat(),
            "week_end": (activity_week + timedelta(days=6)).isoformat(),
            "goal": _goal_progress(session, activity_day),
            "history": historical_history,
            "next_workout": _next_workout(
                session, activity_day, inclusive=False
            ),
        },
        "current": {
            "week_start": current_week.isoformat(),
            "week_end": (current_week + timedelta(days=6)).isoformat(),
            "goal": _goal_progress(session, today),
            "history": current_history,
            "next_workout": _next_workout(session, today, inclusive=True),
        },
        "activity_date": activity_day.isoformat(),
        "today": today.isoformat(),
    }
