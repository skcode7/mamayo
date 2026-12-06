"""Segmentos de una sesión: ejercicios, fases planificadas o laps medidos."""

from __future__ import annotations

from dataclasses import dataclass

from ..analysis.exercises import group_summary, work_groups
from ..models import Activity, ActivityFitMetrics, ScheduledWorkout

PHASE_TYPES = {1: "warmup", 2: "training", 3: "recovery", 4: "cooldown"}
PHASE_LABELS = {
    1: "Calentamiento",
    2: "",
    3: "Recuperación",
    4: "Enfriamiento",
}
TARGET_TYPES = {1: "distance", 2: "time", 3: "climb", 4: "free"}
RUNNING_SPORT_TYPES = (100, 102, 103, 104, 105)
TRAIL_SPORT_TYPES = (101,)
CYCLING_SPORT_TYPES = tuple(range(200, 210))
STRENGTH_SPORT_TYPES = (4, 402)
PLANNED_LAP_TOLERANCE = {"distance": (0.1, 200), "time": (0.1, 60)}


@dataclass
class Segment:
    key: str
    kind: str
    label: str
    source: str
    target: dict | None = None
    measured: dict | None = None
    feedback: str | None = None


def activity_sport(sport_type: int | None, sport_name: str | None = None) -> str:
    name = (sport_name or "").lower()
    if sport_type in TRAIL_SPORT_TYPES or "trail" in name:
        return "trail"
    if sport_type in RUNNING_SPORT_TYPES:
        return "running"
    if sport_type in CYCLING_SPORT_TYPES or any(
        marker in name for marker in ("cycl", "bike", "gravel")
    ):
        return "cycling"
    if sport_type in STRENGTH_SPORT_TYPES or "strength" in name:
        return "strength"
    if sport_type == 400 or "gym" in name:
        return "gym_cardio"
    return "other"


def build_session_segments(
    activity: Activity,
    metrics: ActivityFitMetrics | None,
    planned_workout: ScheduledWorkout | None = None,
) -> tuple[str, list[Segment]]:
    if metrics is not None and metrics.status != "parsed":
        metrics = None
    sets = metrics.sets if metrics else None
    if sets:
        return "strength", _strength_segments(sets)

    sport = activity_sport(activity.sport_type, activity.sport_name)
    if sport not in ("running", "trail", "cycling"):
        return "none", []

    laps = list(metrics.laps or []) if metrics else []
    structure = planned_workout.structure if planned_workout else None
    if isinstance(structure, dict) and structure.get("sections"):
        return "planned", _phase_segments(structure, laps)
    if laps:
        return "fit", _lap_segments(laps)
    return "none", []


def _strength_segments(sets: list[dict]) -> list[Segment]:
    segments = []
    for group in work_groups(sets):
        summary = group_summary(group)
        segments.append(
            Segment(
                key=group.key,
                kind="exercise",
                label=group.label,
                source="strength",
                measured={
                    "series": summary["series"],
                    "repetitions": summary["repetitions"],
                    "duration_seconds": summary["duration_seconds"],
                    "weight_min_kg": summary["weight_min_kg"],
                    "weight_max_kg": summary["weight_max_kg"],
                    "volume_kg": summary["volume_kg"],
                    "rest_avg_seconds": summary["rest_avg_seconds"],
                    "avg_hr": summary["avg_hr"],
                    "max_hr": summary["max_hr"],
                },
            )
        )
    return segments


def _phase_segments(structure: dict, laps: list[dict]) -> list[Segment]:
    phases = _flatten_sections(structure.get("sections") or [])
    used: set[int] = set()
    segments = []
    for phase in phases:
        matched: dict | None = None
        if not phase["group"]:
            for index, lap in enumerate(laps):
                if index in used:
                    continue
                if _matches(phase, lap):
                    matched = lap
                    used.add(index)
                    break
        segments.append(
            Segment(
                key=f"phase:{phase['index']}",
                kind="phase",
                label=phase["label"],
                source="planned",
                target=phase["target"],
                measured=_lap_measured(matched) if matched else None,
            )
        )
    for index, lap in enumerate(laps):
        if index not in used:
            segments.append(_lap_segment(lap, index))
    return segments


def _lap_segments(laps: list[dict]) -> list[Segment]:
    return [_lap_segment(lap, index) for index, lap in enumerate(laps)]


def _lap_segment(lap: dict, index: int) -> Segment:
    lap_key = lap.get("message_index")
    return Segment(
        key=f"lap:{lap_key if lap_key is not None else index}",
        kind="lap",
        label=f"Lap {index + 1}",
        source="fit",
        measured=_lap_measured(lap),
    )


def _flatten_sections(sections: list[dict]) -> list[dict]:
    phases = []
    for section in sections:
        if section.get("intervalGroup") and section.get("sets"):
            phases.append(
                {
                    "index": len(phases),
                    "group": True,
                    "label": _group_label(section),
                    "target": _group_target(section),
                    "section": section,
                }
            )
            continue
        phases.append(
            {
                "index": len(phases),
                "group": False,
                "label": _plain_label(section),
                "target": _plain_target(section),
                "section": section,
            }
        )
    return phases


def _plain_label(section: dict) -> str:
    type_label = PHASE_LABELS.get(section.get("sectionType") or 0, "")
    target = _target_label(section)
    if type_label and target:
        return f"{type_label} · {target}"
    return type_label or target or "Entrenamiento"


def _group_label(section: dict) -> str:
    reps = section.get("repeats") or 1
    members = [
        _target_label(member) for member in section.get("sets") or []
    ]
    member_text = " + ".join(label for label in members if label)
    return f"{reps} × {member_text or 'intervalo'}"


def _plain_target(section: dict) -> dict:
    return {
        "type": TARGET_TYPES.get(section.get("targetType") or 0, "free"),
        "value": section.get("targetValue"),
        "label": _target_label(section),
        "intensity": _intensity_label(section),
    }


def _group_target(section: dict) -> dict:
    return {
        "type": "group",
        "value": None,
        "label": _group_label(section),
        "intensity": _intensity_label(section),
        "repeats": section.get("repeats") or 1,
        "members": [_plain_target(member) for member in section.get("sets") or []],
    }


def _target_label(section: dict) -> str | None:
    target_type = section.get("targetType")
    value = section.get("targetValue")
    if target_type == 1:
        return _format_distance(value)
    if target_type == 2:
        return _format_duration(value)
    if target_type == 3:
        return f"{round(value)} m" if value is not None else None
    if target_type == 4:
        return "Libre"
    return None


def _intensity_label(section: dict) -> str | None:
    intensity_type = section.get("intensityType")
    if intensity_type is None:
        return None
    if section.get("sectionIntensity") is not None:
        return f"Z{section.get('sectionIntensity')}"
    start = section.get("intensityPercentStart")
    end = section.get("intensityPercentEnd")
    suffix = {1: "% LTHR", 2: "% ritmo", 3: "% esfuerzo", 4: "% FTP"}.get(
        intensity_type, "%"
    )
    if start is not None and end is not None:
        return f"{start}–{end} {suffix}"
    start = section.get("intensityValueStart")
    end = section.get("intensityValueEnd")
    if start is None or end is None:
        return None
    if intensity_type == 1:
        return f"{start}–{end} ppm"
    if intensity_type == 2:
        return f"{_format_pace(start)}–{_format_pace(end)} /km"
    if intensity_type == 4:
        return f"{start}–{end} W"
    return f"{start}–{end}"


def _matches(phase: dict, lap: dict) -> bool:
    section = phase["section"]
    target_type = section.get("targetType")
    if target_type == 1:
        target = section.get("targetValue")
        measured = lap.get("distance_meters")
        ratio, absolute = PLANNED_LAP_TOLERANCE["distance"]
    elif target_type == 2:
        target = section.get("targetValue")
        measured = lap.get("duration_seconds")
        ratio, absolute = PLANNED_LAP_TOLERANCE["time"]
    else:
        return False
    if target is None or measured is None:
        return False
    return abs(float(measured) - float(target)) <= max(float(target) * ratio, absolute)


def _lap_measured(lap: dict | None) -> dict | None:
    if lap is None:
        return None
    return {
        "distance_meters": lap.get("distance_meters"),
        "duration_seconds": lap.get("duration_seconds"),
        "pace_seconds_per_km": lap.get("pace_seconds_per_km"),
        "speed_kmh": lap.get("speed_kmh"),
        "avg_hr": lap.get("avg_hr"),
        "max_hr": lap.get("max_hr"),
    }


def _format_distance(meters: float | int | None) -> str | None:
    if meters is None:
        return None
    if float(meters) >= 1000:
        return f"{float(meters) / 1000:.2f} km".replace(".", ",")
    return f"{round(float(meters))} m"


def _format_duration(seconds: float | int | None) -> str | None:
    if seconds is None:
        return None
    total = int(round(float(seconds)))
    hours, remainder = divmod(total, 3600)
    minutes, secs = divmod(remainder, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def _format_pace(seconds: float | int | None) -> str | None:
    if seconds is None:
        return None
    total = int(round(float(seconds)))
    minutes, secs = divmod(total, 60)
    return f"{minutes}:{secs:02d}"
