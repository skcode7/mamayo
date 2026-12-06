"""Construcción del prompt de análisis por deporte en Markdown."""

from __future__ import annotations

from datetime import timedelta, timezone

from ..models import Activity, ActivityFitMetrics, ScheduledWorkout
from ..session_detail.segments import build_session_segments
from .exercises import work_groups

ECUADOR = timezone(timedelta(hours=-5))
RUNNING = "running"
STRENGTH = "strength"
CYCLING = "cycling"
GYM = "gym"
GENERIC = "generic"

QUALITY_MARKERS = ("4x", "interval", "serie", "remate", "progresiv")


def _decimal(value: float | int | None, digits: int = 1) -> str | None:
    if value is None:
        return None
    text = f"{float(value):.{digits}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text.replace(".", ",")


def _fixed_decimal(value: float | int | None, digits: int) -> str | None:
    if value is None:
        return None
    return f"{float(value):.{digits}f}".replace(".", ",")


def _integer(value: float | int | None) -> str | None:
    if value is None:
        return None
    return str(int(round(float(value))))


def format_duration(seconds: float | int | None) -> str | None:
    if seconds is None:
        return None
    total = int(round(float(seconds)))
    hours, remainder = divmod(total, 3600)
    minutes, secs = divmod(remainder, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def format_short_duration(seconds: float | int | None) -> str | None:
    if seconds is None:
        return None
    total = int(round(float(seconds)))
    return f"{total} s" if total < 60 else format_duration(total)


def format_pace(seconds_per_km: float | int | None) -> str | None:
    if seconds_per_km is None:
        return None
    total = int(round(float(seconds_per_km)))
    minutes, secs = divmod(total, 60)
    return f"{minutes}:{secs:02d} /km"


def format_distance(meters: float | int | None) -> str | None:
    if meters is None:
        return None
    return f"{_fixed_decimal(float(meters) / 1000, 2)} km"


def format_local(value) -> str | None:
    if value is None:
        return None
    return value.astimezone(ECUADOR).strftime("%Y-%m-%d %H:%M")


def sport_kind(activity: Activity, summary: dict) -> str:
    sport = str(summary.get("sport") or "").lower()
    sub_sport = str(summary.get("sub_sport") or "").lower()
    name = activity.sport_name.lower()
    if "strength" in name or sub_sport == "strength_training" or sport == "training":
        return STRENGTH
    if (
        "cycl" in name
        or "bike" in name
        or "gravel" in name
        or "cycl" in sub_sport
        or sport in {"cycling", "biking", "bike"}
    ):
        return CYCLING
    if "gym" in name or sport == "generic":
        return GYM
    if "run" in name or sport == "running":
        return RUNNING
    return GENERIC


def _detail(activity: Activity) -> dict:
    if not activity.coros_detail:
        return {}
    return activity.coros_detail.get("parsed") or {}


def _cell(value) -> str:
    if value is None or value == "":
        return "—"
    return str(value)


def _table(headers: list[str], rows: list[list]) -> list[str]:
    lines = [
        "| " + " | ".join(headers) + " |",
        "|" + "|".join("---" for _ in headers) + "|",
    ]
    for row in rows:
        lines.append("| " + " | ".join(_cell(cell) for cell in row) + " |")
    return lines


def _session_block(
    activity: Activity,
    notes: list[str],
    feedback: list[str],
) -> list[str]:
    lines = ["## Contexto de la sesión"]
    lines.append(f"- Sesión: {activity.location or activity.sport_name}")
    local = format_local(activity.started_at)
    if local:
        lines.append(f"- Fecha: {local} (Ecuador)")
    if notes:
        lines.append("- Intención declarada:")
        lines.extend(
            f"  - {note.replace(chr(10), ' ').strip()}" for note in notes
        )
    else:
        lines.append("- Intención declarada: sin intención declarada.")
    if feedback:
        lines.append("- Retroalimentación del usuario:")
        lines.extend(
            f"  - {note.replace(chr(10), ' ').strip()}" for note in feedback
        )
    else:
        lines.append(
            "- Retroalimentación del usuario: sin retroalimentación de la sesión."
        )
    return lines


def _top_climbs(splits: list[dict], limit: int = 2) -> list[str]:
    climbs = [
        (split.get("index"), split.get("ascent_m"))
        for split in splits
        if (split.get("ascent_m") or 0) > 0
    ]
    climbs.sort(key=lambda item: item[1], reverse=True)
    return [f"km {index} (+{_integer(value)} m)" for index, value in climbs[:limit]]


def _summary_block(
    activity: Activity,
    summary: dict,
    kind: str,
    detail: dict,
    structure: dict | None,
    splits: list[dict],
) -> list[str]:
    rows: list[list] = []
    distance = summary.get("distance_meters") or activity.distance_meters
    timer = summary.get("timer_seconds") or activity.duration_seconds
    elapsed = summary.get("elapsed_seconds")
    if distance:
        rows.append(["Distancia", format_distance(distance)])
    if timer:
        value = f"{format_duration(timer)} en movimiento"
        if elapsed and elapsed > timer + 30:
            value += f"; {format_duration(elapsed)} total"
        rows.append(["Duración", value])

    pace = summary.get("pace_seconds_per_km") or activity.avg_pace_seconds_per_km
    adjusted = detail.get("adjusted_pace_seconds_per_km")
    best = detail.get("best_kilometer_seconds_per_km")
    if kind in (RUNNING, CYCLING):
        if kind == RUNNING and pace:
            value = format_pace(pace)
            if adjusted:
                value += f"; ajustado {format_pace(adjusted)}"
            rows.append(["Ritmo", value])
        speed = summary.get("avg_speed_kmh")
        if kind == CYCLING and speed:
            value = f"media {_fixed_decimal(speed, 1)} km/h"
            if summary.get("max_speed_kmh"):
                value += f"; máxima {_fixed_decimal(summary['max_speed_kmh'], 1)} km/h"
            rows.append(["Velocidad", value])
        if kind == RUNNING and best:
            rows.append(["Mejor km", format_pace(best)])
    avg_hr = summary.get("avg_hr") or activity.avg_hr
    max_hr = summary.get("max_hr")
    if avg_hr or max_hr:
        rows.append(
            [
                "FC",
                f"media {_integer(avg_hr) or '—'} / máx {_integer(max_hr) or '—'} ppm",
            ]
        )
    cadence = summary.get("cadence")
    max_cadence = summary.get("max_cadence")
    cadence_unit = summary.get("cadence_unit")
    if cadence and cadence_unit:
        value = f"media {_integer(cadence)} {cadence_unit}"
        if max_cadence:
            value += f" / máx {_integer(max_cadence)} {cadence_unit}"
        rows.append(["Cadencia", value])
    if summary.get("stride_length_m"):
        rows.append(["Zancada", f"{_decimal(summary['stride_length_m'], 2)} m"])
    if summary.get("power_w"):
        rows.append(["Potencia", f"{_integer(summary['power_w'])} W"])
    ascent = summary.get("ascent_m")
    descent = summary.get("descent_m")
    if (ascent not in (None, 0)) or (descent not in (None, 0)):
        value = f"+{_integer(ascent) or 0} / -{_integer(descent) or 0} m"
        climbs = _top_climbs(splits)
        if climbs:
            value += "; subida principal " + ", ".join(climbs)
        rows.append(["Desnivel", value])
    if summary.get("temperature_c") is not None:
        rows.append(
            ["Temperatura", f"{_decimal(summary['temperature_c'], 0)} °C"]
        )
    calories = summary.get("calories") or activity.calories
    if calories:
        rows.append(["Calorías", f"{_integer(calories)} kcal"])
    if kind == STRENGTH:
        if summary.get("work_sets") is not None:
            rows.append(
                [
                    "Series",
                    f"{summary['work_sets']} de trabajo; "
                    f"{summary.get('rest_sets') or 0} de descanso",
                ]
            )
        if summary.get("total_reps") is not None:
            rows.append(
                [
                    "Trabajo",
                    f"{summary['total_reps']} repeticiones; volumen externo "
                    f"{_decimal(summary.get('external_volume_kg'), 1)} kg·rep",
                ]
            )
        if summary.get("rest_seconds") is not None:
            value = f"{format_duration(summary['rest_seconds'])} total"
            if summary.get("rest_sets"):
                value += (
                    f"; {round(summary['rest_seconds'] / summary['rest_sets'])} s "
                    "promedio"
                )
            if summary.get("work_rest_ratio") is not None:
                value += (
                    f"; relación {_decimal(summary['work_rest_ratio'], 1)}:1"
                )
            rows.append(["Descanso", value])
        blocks = (structure or {}).get("blocks") or []
        start = next(
            (block.get("seconds") for block in blocks if block.get("type") == "inicio"),
            None,
        )
        end = next(
            (block.get("seconds") for block in blocks if block.get("type") == "fin"),
            None,
        )
        if start or end:
            parts = []
            if start:
                parts.append(f"{format_duration(start)} al inicio")
            if end:
                parts.append(f"{format_duration(end)} al final")
            rows.append(["Bloques", " y ".join(parts)])
        if summary.get("beyond_sets_seconds"):
            rows.append(
                ["Fuera de series", format_duration(summary["beyond_sets_seconds"])]
            )
    else:
        if summary.get("pause_count"):
            value = (
                f"{summary['pause_count']}, "
                f"{format_duration(summary['pause_seconds'])} en total"
            )
            if summary.get("longest_pause_seconds"):
                value += f"; la mayor {format_duration(summary['longest_pause_seconds'])}"
            rows.append(["Pausas", value])

    rpe = detail.get("perceived_effort")
    rows.append(["Esfuerzo percibido", rpe or "sin dato."])
    load_parts = []
    if detail.get("training_load") is not None:
        load_parts.append(f"carga {_decimal(detail['training_load'], 1)}")
    if detail.get("aerobic_te") is not None:
        load_parts.append(f"TE aeróbico {_decimal(detail['aerobic_te'], 1)}")
    if detail.get("anaerobic_te") is not None:
        load_parts.append(f"TE anaeróbico {_decimal(detail['anaerobic_te'], 1)}")
    if detail.get("training_focus"):
        load_parts.append(f"foco {detail['training_focus']}")
    if detail.get("performance"):
        load_parts.append(f"performance {detail['performance']}")
    if load_parts:
        rows.append(["Carga COROS", "; ".join(load_parts)])
    if kind == RUNNING:
        if summary.get("hr_drift_bpm") is not None:
            rows.append(
                [
                    "Deriva de FC",
                    f"{_integer(summary['hr_drift_bpm'])} ppm entre mitades",
                ]
            )
        percentiles = [
            summary.get("pace_p10_s_km"),
            summary.get("pace_p50_s_km"),
            summary.get("pace_p90_s_km"),
        ]
        if all(value is not None for value in percentiles):
            rows.append(
                [
                    "Ritmo p10/p50/p90",
                    " / ".join(
                        format_pace(value).replace(" /km", "") for value in percentiles
                    )
                    + " /km",
                ]
            )
    lines = ["## Resumen", *_table(["Dato", "Valor"], rows)]
    if not summary:
        lines.append("Métricas FIT: no disponibles.")
    if kind == GYM:
        lines.append("Sin distancia, ritmo, cadencia ni potencia registrados.")
    if kind == GENERIC and summary:
        lines.append("No hay un bloque específico para este deporte.")
    return lines


def _quality_block(notes: list[str], laps: list[dict]) -> list[str]:
    notes_text = " ".join(notes).lower()
    if not any(marker in notes_text for marker in QUALITY_MARKERS):
        return []
    fast = []
    recoveries = []
    for lap in laps:
        duration = lap.get("duration_seconds")
        pace = lap.get("pace_seconds_per_km")
        distance = lap.get("distance_meters") or 0
        cadence = lap.get("cadence") or 0
        if duration and duration <= 35 and pace and pace <= 300 and distance >= 50:
            fast.append(lap)
        elif (
            duration
            and duration >= 30
            and pace
            and pace >= 540
            and cadence <= 140
        ):
            recoveries.append(lap)
    if not fast:
        return []
    rows = []
    for index, lap in enumerate(fast, start=1):
        cadence = lap.get("cadence")
        max_cadence = lap.get("max_cadence")
        cadence_text = _cell(
            f"{_integer(cadence)}/{_integer(max_cadence)}"
            if cadence and max_cadence
            else _integer(cadence) or _integer(max_cadence)
        )
        if cadence_text != "—" and lap.get("cadence_unit"):
            cadence_text += f" {lap['cadence_unit']}"
        rows.append(
            [
                index,
                format_distance(lap.get("distance_meters")),
                format_short_duration(lap.get("duration_seconds")),
                format_pace(lap.get("pace_seconds_per_km")),
                f"{_integer(lap.get('avg_hr')) or '—'}/"
                f"{_integer(lap.get('max_hr')) or '—'}",
                cadence_text,
                f"{_integer(lap.get('power_w'))} W" if lap.get("power_w") else "—",
                f"{_fixed_decimal(lap.get('max_speed_kmh'), 1)} km/h"
                if lap.get("max_speed_kmh")
                else "—",
            ]
        )
    lines = [
        "## Calidad",
        *_table(
            [
                "#",
                "km",
                "Tiempo",
                "Ritmo",
                "FC",
                "Cadencia media/máx",
                "Potencia",
                "Vel. máx",
            ],
            rows,
        ),
    ]
    if recoveries:
        lines.append(
            "Recuperaciones caminando: "
            + "; ".join(
                f"{format_short_duration(lap.get('duration_seconds'))} a "
                f"{format_pace(lap.get('pace_seconds_per_km'))}"
                for lap in recoveries
            )
            + "."
        )
    return lines


def _laps_table(laps: list[dict], kind: str) -> list[str]:
    if kind not in (RUNNING, CYCLING) or not laps:
        return []
    if kind == RUNNING:
        headers = [
            "#",
            "km",
            "Tiempo",
            "Ritmo",
            "FC",
            "Cadencia media/máx",
            "Potencia",
            "Desnivel",
        ]
    else:
        headers = [
            "#",
            "km",
            "Tiempo",
            "Velocidad",
            "FC",
            "Cadencia media/máx",
            "Potencia",
            "Desnivel",
        ]
    rows = []
    for index, lap in enumerate(laps[:50], start=1):
        speed = None
        if kind == CYCLING and lap.get("speed_kmh") is not None:
            speed = f"{_fixed_decimal(lap['speed_kmh'], 1)} km/h"
        rows.append(
            [
                index,
                format_distance(lap.get("distance_meters")),
                format_duration(lap.get("duration_seconds")),
                format_pace(lap.get("pace_seconds_per_km"))
                if kind == RUNNING
                else speed,
                f"{_integer(lap.get('avg_hr')) or '—'}/"
                f"{_integer(lap.get('max_hr')) or '—'}",
                _cadence_cell(lap),
                f"{_integer(lap.get('power_w'))} W" if lap.get("power_w") else "—",
                _elevation_cell(lap),
            ]
        )
    lines = ["## Laps", *_table(headers, rows)]
    if len(laps) > 50:
        lines.append(f"… {len(laps) - 50} laps omitidos.")
    return lines


def _planned_phases_block(
    segments, feedback: dict[str, str], kind: str
) -> list[str]:
    phases = [segment for segment in segments if segment.kind == "phase"]
    if not phases:
        return []
    rows = []
    for segment in phases:
        target = segment.target or {}
        measured = segment.measured or {}
        rows.append(
            [
                segment.label,
                target.get("intensity") or "—",
                format_distance(measured.get("distance_meters")),
                format_duration(measured.get("duration_seconds")),
                (
                    format_pace(measured.get("pace_seconds_per_km"))
                    if kind == RUNNING
                    else (
                        f"{_fixed_decimal(measured.get('speed_kmh'), 1)} km/h"
                        if measured.get("speed_kmh") is not None
                        else "—"
                    )
                ),
                f"{_integer(measured.get('avg_hr')) or '—'}/"
                f"{_integer(measured.get('max_hr')) or '—'}",
                feedback.get(segment.key) or "—",
            ]
        )
    return [
        "## Fases del workout planificado",
        *_table(
            [
                "Fase",
                "Intensidad",
                "Distancia",
                "Tiempo",
                "Ritmo" if kind == RUNNING else "Velocidad",
                "FC",
                "Retroalimentación",
            ],
            rows,
        ),
        "",
    ]


def _heart_rate_block(heart_rate: dict) -> list[str]:
    summary = heart_rate.get("summary") or {}
    lines = [
        "## Frecuencia cardíaca",
        f"- FC media {_decimal(summary.get('avg'))} ppm; mínimo "
        f"{_integer(summary.get('min')) or '—'}; máximo "
        f"{_integer(summary.get('max')) or '—'}; "
        f"{summary.get('minutes') or 0} minutos.",
    ]
    zones = heart_rate.get("zones")
    if zones:
        rows = [
            [
                zone["zone"],
                zone["label"],
                f"{zone['min_bpm']}–{zone['max_bpm']}",
                format_duration(zone["seconds"]),
                f"{_decimal(zone['percent'])} %",
            ]
            for zone in zones
        ]
        lines.extend(
            _table(
                ["Zona", "Nombre", "Rango", "Tiempo", "%"],
                rows,
            )
        )
    else:
        lines.append("- Zonas: sin FC máxima en el perfil.")
    buckets = _five_minute_buckets(heart_rate.get("buckets") or [])
    if buckets:
        rows = [
            [
                str(bucket.get("at") or "")[:16].replace("T", " "),
                _decimal(bucket.get("avg")),
                _integer(bucket.get("min")) or "—",
                _integer(bucket.get("max")) or "—",
            ]
            for bucket in buckets
        ]
        lines.extend(_table(["Minuto", "FC media", "FC mín", "FC máx"], rows))
    lines.append("")
    return lines


def _five_minute_buckets(buckets: list[dict]) -> list[dict]:
    if len(buckets) <= 40:
        return buckets
    grouped = []
    for index in range(0, len(buckets), 5):
        chunk = buckets[index : index + 5]
        samples = sum(int(bucket.get("samples") or 0) for bucket in chunk)
        if not samples:
            continue
        grouped.append(
            {
                "at": chunk[0].get("at"),
                "samples": samples,
                "avg": round(
                    sum(
                        float(bucket.get("avg") or 0)
                        * int(bucket.get("samples") or 0)
                        for bucket in chunk
                    )
                    / samples,
                    1,
                ),
                "min": min(bucket["min"] for bucket in chunk),
                "max": max(bucket["max"] for bucket in chunk),
            }
        )
    return grouped


def _splits_table(splits: list[dict], kind: str) -> list[str]:
    if kind not in (RUNNING, CYCLING) or not splits:
        return []
    headers = [
        "#",
        "km",
        "Tiempo",
        "Ritmo" if kind == RUNNING else "Velocidad",
        "FC",
        "Cadencia media/máx",
        "Potencia",
        "Desnivel",
    ]
    rows = []
    for split in splits[:50]:
        speed = None
        if kind == CYCLING and split.get("speed_kmh") is not None:
            speed = f"{_fixed_decimal(split['speed_kmh'], 1)} km/h"
        rows.append(
            [
                split.get("index"),
                format_distance(split.get("distance_meters")),
                format_duration(split.get("duration_seconds")),
                format_pace(split.get("pace_seconds_per_km"))
                if kind == RUNNING
                else speed,
                f"{_integer(split.get('avg_hr')) or '—'}/"
                f"{_integer(split.get('max_hr')) or '—'}",
                _cadence_cell(split),
                f"{_integer(split.get('power_w'))} W"
                if split.get("power_w")
                else "—",
                _elevation_cell(split),
            ]
        )
    lines = ["## Splits", *_table(headers, rows)]
    if len(splits) > 50:
        lines.append(f"… {len(splits) - 50} splits omitidos.")
    return lines


def _cadence_cell(row: dict) -> str:
    cadence = row.get("cadence")
    max_cadence = row.get("max_cadence")
    unit = row.get("cadence_unit") or ""
    if cadence and max_cadence:
        return f"{_integer(cadence)}/{_integer(max_cadence)} {unit}".strip()
    if cadence:
        return f"{_integer(cadence)} {unit}".strip()
    if max_cadence:
        return f"máx {_integer(max_cadence)} {unit}".strip()
    return "—"


def _elevation_cell(row: dict) -> str:
    ascent = row.get("ascent_m") or 0
    descent = row.get("descent_m") or 0
    if ascent == 0 and descent == 0:
        return "—"
    return f"+{_integer(ascent)}/-{_integer(descent)}"


def _exercise_table(sets: list[dict]) -> list[str]:
    groups = work_groups(sets)
    if not groups:
        return []
    rows = []
    for group in groups[:12]:
        items = group.sets
        label = group.label
        series = len(items)
        reps = [row.get("repetitions") for row in items]
        durations = [row.get("duration_seconds") for row in items]
        weights = [
            row.get("weight_kg") for row in items if row.get("weight_kg") is not None
        ]
        volume = sum(row.get("volume_kg") or 0 for row in items)
        rests = [
            row.get("rest_after_seconds")
            for row in items
            if row.get("rest_after_seconds") is not None
        ]
        fc_values = [
            (row.get("duration_seconds") or 0, row.get("avg_hr"))
            for row in items
            if row.get("avg_hr") is not None
        ]
        fc_max = [row.get("max_hr") for row in items if row.get("max_hr") is not None]
        rows.append(
            [
                label,
                series,
                _reps_cell(reps, durations),
                _weight_cell(weights),
                f"{_decimal(volume, 1)} kg·rep" if volume else "—",
                f"{round(sum(rests) / len(rests))} s" if rests else "—",
                _fc_cell(fc_values, fc_max),
            ]
        )
    lines = [
        "## Ejercicios",
        *_table(
            ["Ejercicio", "Series", "Reps", "Peso", "Volumen", "Descanso", "FC"],
            rows,
        ),
    ]
    if len(groups) > 12:
        lines.append(f"… {len(groups) - 12} ejercicios omitidos.")
    return lines


def _exercise_feedback_block(sets: list[dict], feedback: dict[str, str]) -> list[str]:
    if not feedback:
        return []
    lines = []
    for group in work_groups(sets):
        text = feedback.get(group.key)
        if text:
            lines.append(f"- {group.label}: {text.replace(chr(10), ' ').strip()}")
    if not lines:
        return []
    return ["## Retroalimentación por ejercicio", *lines]


def _reps_cell(reps: list, durations: list) -> str:
    if reps and all(value == reps[0] for value in reps) and reps[0] is not None:
        return str(reps[0])
    if any(value not in (None, 0) for value in reps):
        return "/".join(str(value or 0) for value in reps)
    if durations and all(value == durations[0] for value in durations):
        return format_short_duration(durations[0])
    return "—"


def _weight_cell(weights: list[float]) -> str:
    if not weights:
        return "—"
    low, high = min(weights), max(weights)
    if low == high:
        return f"{_decimal(low, 1)} kg"
    return f"{_decimal(low, 1)}–{_decimal(high, 1)} kg"


def _fc_cell(values: list[tuple[float, int]], maxima: list[int]) -> str:
    if not values:
        return "—"
    total = sum(duration for duration, _ in values)
    average = (
        round(sum(duration * hr for duration, hr in values) / total, 1)
        if total
        else None
    )
    max_hr = max(maxima) if maxima else None
    return f"{_decimal(average, 1) or '—'}/{_integer(max_hr) or '—'}"


def _goal_line(goal: dict | None) -> list[str]:
    if not goal:
        return ["- Sin objetivo registrado."]
    target = goal.get("target_meters")
    current = goal.get("current_km")
    as_of = goal.get("as_of")
    suffix = f" al {as_of}" if as_of else ""
    if target:
        percent = goal.get("percent")
        return [
            f"- Objetivo: {_decimal(target / 1000, 1)} km; "
            f"acumulado{suffix}: {_decimal(current, 1)} km ({percent or 0}%).",
            f"- Semana anterior: {_decimal(goal.get('previous_km'), 1)} km.",
        ]
    return [
        f"- Objetivo: sin objetivo registrado; acumulado{suffix}: "
        f"{_decimal(current, 1)} km.",
        f"- Semana anterior: {_decimal(goal.get('previous_km'), 1)} km.",
    ]


def _history_line(history: dict | None, label: str = "Historial") -> str:
    if not history:
        return f"- {label}: sin actividades recientes."
    parts = []
    if history.get("runs"):
        parts.append(
            f"{history['runs']} runs ({_decimal(history.get('run_km'), 1)} km)"
        )
    if history.get("strength"):
        parts.append(f"{history['strength']} fuerza")
    if history.get("gym"):
        parts.append(f"{history['gym']} gym cardio")
    if history.get("cycling"):
        parts.append(f"{history['cycling']} ciclismo")
    if not parts:
        return f"- {label}: sin actividades recientes."
    return f"- {label}: " + ", ".join(parts) + "."


def _quality_line(history: dict | None) -> str:
    quality = (history or {}).get("last_quality")
    if not quality:
        return "- Sin sesión de calidad registrada."
    return (
        f"- Última calidad: {quality['date']} · {quality['sport_name']} · "
        f"“{quality['note']}”."
    )


def _workout_line(workout: dict | None, prefix: str) -> str:
    if not workout:
        return f"- {prefix}: sin sesión planificada."
    duration = (
        f"{round(workout['estimated_seconds'] / 60)} min"
        if workout.get("estimated_seconds")
        else "sin duración"
    )
    name = workout.get("name") or "sin nombre"
    detail = " (sin detalle de ejercicios)" if workout.get("is_code") else ""
    return (
        f"- {prefix}: {workout['date']} · {workout['sport']} · {duration} · "
        f"{name}{detail}."
    )


def _context_blocks(context: dict | None) -> list[str]:
    context = context or {}
    historical = context.get("historical")
    current = context.get("current")
    lines = ["## Contexto histórico (semana de la actividad)"]
    if not historical:
        lines.append("- Sin contexto histórico disponible.")
    else:
        lines.append(
            f"- Semana: {historical.get('week_start')} a {historical.get('week_end')}."
        )
        lines.extend(_goal_line(historical.get("goal")))
        lines.append(_history_line(historical.get("history"), "Historial (14 días)"))
        lines.append(_quality_line(historical.get("history")))
        lines.append(
            _workout_line(
                historical.get("next_workout"),
                "Próxima sesión tras la actividad",
            )
        )
    lines.append("## Contexto actual (para la recomendación)")
    if not current:
        lines.append("- Sin contexto actual disponible.")
    else:
        lines.append(
            f"- Semana actual: {current.get('week_start')} a {current.get('week_end')}."
        )
        lines.extend(_goal_line(current.get("goal")))
        lines.append(_history_line(current.get("history"), "Historial (7 días)"))
        lines.append(
            _workout_line(current.get("next_workout"), "Próxima sesión desde hoy")
        )
    return lines


def _instructions(kind: str) -> str:
    return (
        "Responde en español de Ecuador con tú y sin voseo, en tres secciones breves "
        "y máximo 350 palabras:\n"
        "1. Lectura de la sesión: qué pasó y por qué, conectando las métricas "
        "relevantes (FC, ritmo o carga, desnivel, calor y cadencia cuando existan).\n"
        "2. Lo que hiciste bien y qué cuidar: reconoce las decisiones de "
        "autorregulación (caminar, bajar el ritmo) y no las trates como fallos.\n"
        "3. Para la próxima: usa el contexto actual (objetivo semanal y próxima "
        "sesión) para proponer un ajuste concreto. Calcula el faltante con el "
        "acumulado de la semana actual; no uses los kilómetros de la actividad ni "
        "el historial de 7 días como acumulado semanal, y no mezcles la semana "
        "histórica con la actual.\n"
        "Si hay retroalimentación del usuario, úsala para interpretar la sesión y "
        "para la próxima, y menciona si contradice los datos sin asumir la causa. "
        "Si hay fases planificadas, úsalas como referencia y no etiquetes laps por "
        "su posición. No repitas todos los números. No digas que falta un dato que "
        "aparece en las tablas. No inventes sesiones, ejercicios, kilómetros, "
        "distancias ni zonas. No des diagnóstico médico."
    )


def build_prompt(
    activity: Activity,
    notes: list[str],
    metrics: ActivityFitMetrics | None = None,
    context: dict | None = None,
    *,
    feedback: list[str] | None = None,
    exercise_feedback: dict[str, str] | None = None,
    planned_workout: ScheduledWorkout | None = None,
    heart_rate: dict | None = None,
) -> str:
    summary = (
        metrics.summary
        if metrics is not None and metrics.status == "parsed" and metrics.summary
        else {}
    )
    laps = metrics.laps if metrics is not None and metrics.status == "parsed" else []
    sets = metrics.sets if metrics is not None and metrics.status == "parsed" else []
    splits = (
        metrics.splits if metrics is not None and metrics.status == "parsed" else []
    )
    structure = metrics.structure if metrics is not None else None
    kind = sport_kind(activity, summary or {})
    detail = _detail(activity)
    lines = _session_block(activity, notes, feedback or [])
    lines.extend(
        _summary_block(
            activity,
            summary or {},
            kind,
            detail,
            structure,
            splits or [],
        )
    )
    if kind == RUNNING:
        lines.extend(_quality_block(notes, laps or []))
    if kind in (RUNNING, CYCLING) and planned_workout is not None:
        _, segments = build_session_segments(activity, metrics, planned_workout)
        lines.extend(
            _planned_phases_block(segments, exercise_feedback or {}, kind)
        )
    if kind in (RUNNING, CYCLING):
        lines.extend(_laps_table(laps or [], kind))
        lines.extend(_splits_table(splits or [], kind))
    if kind == STRENGTH:
        lines.extend(_exercise_table(sets or []))
        lines.extend(_exercise_feedback_block(sets or [], exercise_feedback or {}))
    if heart_rate and kind not in (RUNNING, CYCLING, STRENGTH):
        lines.extend(_heart_rate_block(heart_rate))
    lines.extend(_context_blocks(context))
    lines.extend(["", "## Respuesta", _instructions(kind)])
    return "\n".join(lines)
