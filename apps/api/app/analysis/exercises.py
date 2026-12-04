from __future__ import annotations

from dataclasses import dataclass, field

WORK_BLOCK = "trabajo"
UNKNOWN_CATEGORY = "sin_categoria"

CATEGORY_ES = {
    "bench_press": "Press de banca",
    "calf_raise": "Elevación de talones",
    "carry": "Transporte",
    "core": "Core",
    "crunch": "Abdominales",
    "curl": "Curl",
    "deadlift": "Peso muerto",
    "hip_stability": "Estabilidad de cadera",
    "leg_raise": "Elevación de piernas",
    "lateral_raise": "Elevación lateral",
    "lunge": "Zancada",
    "plank": "Plancha",
    "pull_up": "Dominadas",
    "push_up": "Flexiones",
    "row": "Remo",
    "shoulder_press": "Press de hombros",
    "squat": "Sentadilla",
    "total_body": "Cuerpo completo",
}


def exercise_key(category: str | None, subtype: str | None) -> str:
    return f"{category or UNKNOWN_CATEGORY}:{subtype or ''}"


def exercise_label(category: str | None, subtype: str | None) -> str:
    base = CATEGORY_ES.get(category or "", category or "Sin categoría")
    return f"{base} ({subtype})" if subtype else base


@dataclass
class ExerciseGroup:
    key: str
    label: str
    sets: list[dict] = field(default_factory=list)


def work_groups(sets: list[dict] | None) -> list[ExerciseGroup]:
    """Agrupa los sets de trabajo por categoría y subtipo, en orden de aparición."""

    groups: dict[str, ExerciseGroup] = {}
    for row in sets or []:
        if row.get("block") != WORK_BLOCK:
            continue
        category = row.get("category")
        subtype = row.get("exercise")
        key = exercise_key(category, subtype)
        group = groups.get(key)
        if group is None:
            group = ExerciseGroup(
                key=key, label=exercise_label(category, subtype)
            )
            groups[key] = group
        group.sets.append(row)
    return list(groups.values())


def group_summary(group: ExerciseGroup) -> dict:
    items = group.sets
    weights = [row["weight_kg"] for row in items if row.get("weight_kg") is not None]
    rests = [
        row["rest_after_seconds"]
        for row in items
        if row.get("rest_after_seconds") is not None
    ]
    fc_pairs = [
        (row.get("duration_seconds") or 0, row["avg_hr"])
        for row in items
        if row.get("avg_hr") is not None
    ]
    total = sum(duration for duration, _ in fc_pairs)
    maxima = [row["max_hr"] for row in items if row.get("max_hr") is not None]
    return {
        "series": len(items),
        "repetitions": [row.get("repetitions") for row in items],
        "duration_seconds": [row.get("duration_seconds") for row in items],
        "weight_min_kg": min(weights) if weights else None,
        "weight_max_kg": max(weights) if weights else None,
        "volume_kg": round(sum(row.get("volume_kg") or 0 for row in items), 1),
        "rest_avg_seconds": round(sum(rests) / len(rests)) if rests else None,
        "avg_hr": round(sum(d * hr for d, hr in fc_pairs) / total, 1) if total else None,
        "max_hr": max(maxima) if maxima else None,
    }
