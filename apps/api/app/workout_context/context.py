"""Contexto de perfil, carga, calendario y estructura para generar workouts.

Solo describe datos medidos o declarados. Un valor ausente queda en `None` o en una
lista vacía y se marca en `missing`; nunca se estima ni se rellena con cero.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from datetime import UTC, date, datetime, time, timedelta
from statistics import fmean

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..goals.repository import RUNNING_SPORT_TYPES
from ..models import Activity, ActivityNote, ScheduledWorkout
from ..plans.repository import ScheduleRepository
from ..profile.repository import (
    BodyMeasurementRepository,
    FitnessSnapshotRepository,
    UserProfileRepository,
)
from ..time import DEFAULT_TIMEZONE, local_date

WINDOWS = (7, 14)
UPCOMING_DAYS = 7
SCHEDULE_LIMIT = 200
STRENGTH_SPORT_TYPES = (4, 402)
GYM_SPORT_TYPES = (400,)
CYCLING_SPORT_TYPES = tuple(range(200, 210))
BASIC_COURSE_KEYS = frozenset({"dayNo", "courseName", "courseDescription", "sportType"})
SPORT_ONLY_NOTE = (
    "Solo se conocen deporte, duración y estado; COROS no entrega ejercicios, "
    "series ni pesos. No se infieren."
)
MISSING_STRUCTURE_NOTE = "Sin estructura detallada en COROS."


def build_workout_context(
    session: Session,
    *,
    today: date | None = None,
    activity: Activity | None = None,
) -> dict:
    profile = UserProfileRepository(session).get()
    timezone = profile.timezone if profile else DEFAULT_TIMEZONE
    reference = today or local_date(timezone)
    days_by_activity = _activities_by_day(session, timezone, reference)
    context = {
        "as_of": reference.isoformat(),
        "timezone": timezone,
        "profile": _profile_section(session, profile),
        "windows": {
            f"last_{days}_days": _window(days, reference, days_by_activity)
            for days in WINDOWS
        },
        "upcoming": _upcoming(session, reference),
    }
    if activity is not None:
        context["activity"] = _activity_section(session, activity, timezone)
    return context


def _profile_section(session: Session, profile) -> dict:
    weight = BodyMeasurementRepository(session).latest()
    threshold = next(
        (
            row.threshold_pace_seconds_per_km
            for row in FitnessSnapshotRepository(session).list()
            if row.threshold_pace_seconds_per_km is not None
        ),
        None,
    )
    values = {
        "max_hr": profile.max_hr if profile else None,
        "hr_zones": profile.hr_zones if profile else None,
        "weight_kg": weight.weight_kg if weight else None,
        "threshold_pace_seconds_per_km": threshold,
        "training_preferences": profile.training_preferences if profile else None,
    }
    return {
        **values,
        "missing": [key for key, value in values.items() if _absent(value)],
    }


def _activities_by_day(
    session: Session, timezone: str, reference: date
) -> dict[date, list[Activity]]:
    first = reference - timedelta(days=max(WINDOWS) - 1)
    start_at = datetime.combine(first - timedelta(days=1), time.min, tzinfo=UTC)
    end_at = datetime.combine(reference + timedelta(days=2), time.min, tzinfo=UTC)
    rows = session.scalars(
        select(Activity).where(
            Activity.deleted_at.is_(None),
            Activity.started_at >= start_at,
            Activity.started_at < end_at,
        )
    ).all()
    grouped: dict[date, list[Activity]] = defaultdict(list)
    for row in rows:
        if row.started_at is not None:
            grouped[local_date(timezone, row.started_at)].append(row)
    return grouped


def _window(days: int, reference: date, by_day: dict[date, list[Activity]]) -> dict:
    start = reference - timedelta(days=days - 1)
    rows = [
        row
        for day, items in by_day.items()
        if start <= day <= reference
        for row in items
    ]
    parsed = [_parsed(row) for row in rows]
    loads = _numbers(item.get("training_load") for item in parsed)
    aerobic = _numbers(item.get("aerobic_te") for item in parsed)
    anaerobic = _numbers(item.get("anaerobic_te") for item in parsed)
    efforts = Counter(
        item["perceived_effort"]
        for item in parsed
        if isinstance(item.get("perceived_effort"), str)
    )
    running = [row for row in rows if row.sport_type in RUNNING_SPORT_TYPES]
    distances = [row.distance_meters for row in running if row.distance_meters is not None]
    active_days = {day for day, items in by_day.items() if items}
    return {
        "from": start.isoformat(),
        "to": reference.isoformat(),
        "activities": len(rows),
        "sessions_by_sport": dict(
            Counter(_sport_key(row.sport_type, row.sport_name) for row in rows)
        ),
        "running_km": round(sum(distances) / 1000, 1),
        "training_load": {"total": round(sum(loads), 1), "with_data": len(loads)},
        "aerobic_te_avg": _average(aerobic),
        "anaerobic_te_avg": _average(anaerobic),
        "perceived_effort": dict(efforts),
        "consecutive_days": _streak(active_days, reference, days),
        "missing": {
            "training_load": len(rows) - len(loads),
            "aerobic_te": len(rows) - len(aerobic),
            "anaerobic_te": len(rows) - len(anaerobic),
            "perceived_effort": len(rows) - sum(efforts.values()),
            "running_distance": len(running) - len(distances),
        },
    }


def _upcoming(session: Session, reference: date) -> dict:
    end = reference + timedelta(days=UPCOMING_DAYS - 1)
    rows, _ = ScheduleRepository(session).list(
        limit=SCHEDULE_LIMIT,
        offset=0,
        from_date=reference,
        to_date=end,
    )
    by_day: dict[date, list[dict]] = defaultdict(list)
    for row in rows:
        by_day[row.date].append(_session_item(row))
    days = []
    for offset in range(UPCOMING_DAYS):
        day = reference + timedelta(days=offset)
        sessions = by_day.get(day, [])
        days.append(
            {"date": day.isoformat(), "free": not sessions, "sessions": sessions}
        )
    return {
        "from": reference.isoformat(),
        "to": end.isoformat(),
        "free_dates": [item["date"] for item in days if item["free"]],
        "days": days,
    }


def _session_item(row: ScheduledWorkout) -> dict:
    structure = row.structure if isinstance(row.structure, dict) else None
    detail = _detail_level(structure)
    sport = _sport_key(row.sport_type, "")
    note = None
    if detail == "sport_only":
        note = SPORT_ONLY_NOTE
    elif detail == "missing":
        note = MISSING_STRUCTURE_NOTE
    return {
        "date": row.date.isoformat(),
        "name": row.name,
        "sport": sport,
        "sport_type": row.sport_type,
        "estimated_seconds": row.estimated_seconds,
        "status": row.status,
        "detail": detail,
        "detail_note": note,
        "structure": structure,
    }


def _activity_section(session: Session, activity: Activity, timezone: str) -> dict:
    parsed = _parsed(activity)
    notes = session.scalars(
        select(ActivityNote)
        .where(ActivityNote.activity_id == activity.id)
        .order_by(ActivityNote.created_at.asc(), ActivityNote.id.asc())
    ).all()
    return {
        "id": activity.id,
        "date": (
            local_date(timezone, activity.started_at).isoformat()
            if activity.started_at
            else None
        ),
        "sport": _sport_key(activity.sport_type, activity.sport_name),
        "duration_seconds": activity.duration_seconds,
        "distance_meters": activity.distance_meters,
        "training_load": _number(parsed.get("training_load")),
        "aerobic_te": _number(parsed.get("aerobic_te")),
        "anaerobic_te": _number(parsed.get("anaerobic_te")),
        "perceived_effort": parsed.get("perceived_effort") or None,
        "notes": [{"kind": note.kind, "content": note.content} for note in notes],
    }


def _detail_level(structure: dict | None) -> str:
    if not structure:
        return "missing"
    if set(structure) - BASIC_COURSE_KEYS:
        return "structure"
    return "sport_only"


def _sport_key(sport_type: int | None, sport_name: str | None) -> str:
    name = (sport_name or "").lower()
    if sport_type == 1:
        return "running"
    if sport_type == 2:
        return "cycling"
    if sport_type == 5:
        return "trail"
    if sport_type in RUNNING_SPORT_TYPES:
        return "running"
    if sport_type in STRENGTH_SPORT_TYPES or "strength" in name:
        return "strength"
    if sport_type in GYM_SPORT_TYPES or "gym" in name:
        return "gym"
    if sport_type in CYCLING_SPORT_TYPES or any(
        marker in name for marker in ("cycl", "bike", "gravel")
    ):
        return "cycling"
    return "other"


def _parsed(row: Activity) -> dict:
    detail = row.coros_detail if isinstance(row.coros_detail, dict) else {}
    parsed = detail.get("parsed")
    return parsed if isinstance(parsed, dict) else {}


def _streak(active_days: set[date], reference: date, limit: int) -> int:
    count = 0
    day = reference
    while count < limit and day in active_days:
        count += 1
        day -= timedelta(days=1)
    return count


def _number(value) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def _numbers(values) -> list[float]:
    return [number for number in (_number(value) for value in values) if number is not None]


def _average(values: list[float]) -> float | None:
    return round(fmean(values), 1) if values else None


def _absent(value) -> bool:
    return value is None or value == [] or value == {}
