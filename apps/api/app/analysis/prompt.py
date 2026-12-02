"""Construcción del prompt de análisis por deporte."""

from __future__ import annotations

from datetime import timedelta, timezone

from ..models import Activity, ActivityFitMetrics

ECUADOR = timezone(timedelta(hours=-5))
RUNNING = "running"
STRENGTH = "strength"
CYCLING = "cycling"
GYM = "gym"
GENERIC = "generic"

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
    "lunge": "Zancada",
    "plank": "Plancha",
    "pull_up": "Dominadas",
    "push_up": "Flexiones",
    "row": "Remo",
    "shoulder_press": "Press de hombros",
    "squat": "Sentadilla",
    "total_body": "Cuerpo completo",
}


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
    if "cycl" in name or "cycl" in sub_sport or sport in {"cycling", "biking", "bike"}:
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


def _join(parts: list[str | None]) -> str:
    return "; ".join(part for part in parts if part)


def _common_header(
    activity: Activity,
    summary: dict,
    kind: str,
    detail: dict,
    structure: dict | None = None,
) -> list[str]:
    title = {
        RUNNING: "Analiza esta salida de running.",
        STRENGTH: "Analiza esta sesión de fuerza.",
        CYCLING: "Analiza esta salida en bicicleta.",
        GYM: "Analiza esta sesión de gym cardio.",
        GENERIC: "Analiza esta actividad de entrenamiento.",
    }[kind]
    lines = [title, ""]
    session = activity.location or activity.sport_name
    lines.append(f"Sesión: {session}")
    local = format_local(activity.started_at)
    if local:
        lines.append(f"Fecha: {local} (Ecuador)")

    distance = summary.get("distance_meters") or activity.distance_meters
    timer = summary.get("timer_seconds") or activity.duration_seconds
    elapsed = summary.get("elapsed_seconds")
    if distance:
        lines.append(f"Distancia: {format_distance(distance)}")
    if timer:
        duration = f"Duración: {format_duration(timer)} en movimiento"
        if elapsed and elapsed > timer + 30:
            duration += f"; {format_duration(elapsed)} total"
        lines.append(duration)

    pace = summary.get("pace_seconds_per_km") or activity.avg_pace_seconds_per_km
    if kind in (RUNNING, CYCLING):
        if kind == RUNNING and pace:
            pace_text = f"Ritmo: {format_pace(pace)} en movimiento"
            if elapsed and distance:
                total_pace = format_pace(float(elapsed) / (float(distance) / 1000))
                pace_text += f"; {total_pace} total"
            lines.append(pace_text)
        speed = summary.get("avg_speed_kmh")
        if kind == CYCLING and speed:
            speed_text = f"Velocidad: media {_fixed_decimal(speed, 1)} km/h"
            if summary.get("max_speed_kmh"):
                speed_text += (
                    f"; máxima {_fixed_decimal(summary['max_speed_kmh'], 1)} km/h"
                )
            lines.append(speed_text)

    avg_hr = summary.get("avg_hr") or activity.avg_hr
    max_hr = summary.get("max_hr")
    if avg_hr or max_hr:
        hr = "FC:"
        if avg_hr:
            hr += f" media {avg_hr}"
        if max_hr:
            hr += f", máx {max_hr}"
        lines.append(f"{hr} ppm")

    cadence = summary.get("cadence")
    cadence_unit = summary.get("cadence_unit")
    if cadence and cadence_unit:
        parts = [f"Cadencia: {_decimal(cadence, 0)} {cadence_unit}"]
        if summary.get("stride_length_m"):
            parts.append(f"zancada: {_decimal(summary['stride_length_m'], 2)} m")
        if summary.get("power_w"):
            parts.append(f"potencia: {summary['power_w']} W")
        lines.append(_join(parts))
    elif summary.get("power_w"):
        lines.append(f"Potencia: {summary['power_w']} W")

    ascent = summary.get("ascent_m")
    descent = summary.get("descent_m")
    if (ascent not in (None, 0)) or (descent not in (None, 0)):
        lines.append(f"Desnivel: +{ascent or 0} / -{descent or 0} m")

    if summary.get("temperature_c") is not None:
        lines.append(f"Temperatura media: {_decimal(summary['temperature_c'], 0)} °C")
    if summary.get("calories") or activity.calories:
        lines.append(f"Calorías: {summary.get('calories') or activity.calories} kcal")

    if kind == GYM:
        lines.append(
            "No hay distancia, ritmo, cadencia ni potencia registrados."
        )
    if kind == GENERIC:
        lines.append("No hay un bloque específico para este deporte.")
    if kind == STRENGTH:
        work_sets = summary.get("work_sets")
        rest_sets = summary.get("rest_sets")
        if work_sets is not None:
            lines.append(f"Series de trabajo: {work_sets}; descansos: {rest_sets}")
        if summary.get("total_reps") is not None:
            lines.append(
                f"Trabajo: {summary['total_reps']} repeticiones; volumen externo "
                f"{_decimal(summary.get('external_volume_kg'), 1)} kg·rep "
                "(peso × repeticiones; no incluye peso corporal)"
            )
        if summary.get("rest_seconds") is not None:
            rest_text = (
                f"Descanso: {format_duration(summary['rest_seconds'])} total"
            )
            if summary.get("rest_sets"):
                rest_text += (
                    f", {round(summary['rest_seconds'] / summary['rest_sets'])} s promedio"
                )
            if summary.get("work_rest_ratio") is not None:
                rest_text += (
                    f"; relación trabajo/descanso "
                    f"{_decimal(summary['work_rest_ratio'], 1)}:1"
                )
            lines.append(rest_text)
        blocks = (structure or {}).get("blocks") or []
        start_block = next(
            (
                block.get("seconds")
                for block in blocks
                if block.get("type") == "inicio"
            ),
            None,
        )
        end_block = next(
            (block.get("seconds") for block in blocks if block.get("type") == "fin"),
            None,
        )
        if start_block or end_block:
            block_parts = []
            if start_block:
                block_parts.append(f"{format_duration(start_block)} al inicio")
            if end_block:
                block_parts.append(f"{format_duration(end_block)} al final")
            lines.append(
                "Bloques de cuerpo completo: "
                + " y ".join(block_parts)
                + "; no se cuentan como trabajo"
            )
        elif summary.get("block_seconds"):
            lines.append(
                "Bloques de cuerpo completo: "
                f"{format_duration(summary['block_seconds'])} en total; "
                "no se cuentan como trabajo"
            )
        if summary.get("beyond_sets_seconds"):
            lines.append(
                f"Fuera de series: {format_duration(summary['beyond_sets_seconds'])}"
            )
    elif summary.get("pause_count"):
        pause_text = (
            f"Pausas: {summary['pause_count']}, "
            f"{format_duration(summary['pause_seconds'])} en total"
        )
        if summary.get("longest_pause_seconds"):
            pause_text += (
                f"; la mayor {format_duration(summary['longest_pause_seconds'])}"
            )
        lines.append(pause_text)

    rpe = detail.get("perceived_effort")
    if rpe:
        lines.append(f"Esfuerzo percibido: {rpe}")
    else:
        lines.append("Esfuerzo percibido: sin dato.")

    load_parts = []
    if detail.get("training_load") is not None:
        load_parts.append(f"Carga COROS: {_decimal(detail['training_load'], 1)}")
    if detail.get("aerobic_te") is not None:
        load_parts.append(f"TE aeróbico {_decimal(detail['aerobic_te'], 1)}")
    if detail.get("anaerobic_te") is not None:
        load_parts.append(f"TE anaeróbico {_decimal(detail['anaerobic_te'], 1)}")
    if detail.get("training_focus"):
        load_parts.append(f"foco {detail['training_focus']}")
    if detail.get("performance"):
        load_parts.append(f"performance {detail['performance']}")
    if load_parts:
        lines.append(_join(load_parts))

    if kind == RUNNING:
        if summary.get("hr_drift_bpm") is not None:
            drift = _decimal(summary["hr_drift_bpm"], 0)
            lines.append(f"Deriva de FC: {drift} ppm entre la primera y la segunda mitad.")
        percentiles = [
            summary.get("pace_p10_s_km"),
            summary.get("pace_p50_s_km"),
            summary.get("pace_p90_s_km"),
        ]
        if all(value is not None for value in percentiles):
            lines.append(
                "Ritmo p10/p50/p90: "
                + " / ".join(format_pace(value).replace(" /km", "") for value in percentiles)
                + " /km"
            )
    return lines


def _laps_block(laps: list[dict], kind: str) -> list[str]:
    if kind not in (RUNNING, CYCLING) or not laps:
        return []
    lines = ["", "Laps:"]
    for index, lap in enumerate(laps[:50], start=1):
        parts = [
            f"{index}. {format_distance(lap.get('distance_meters'))} en "
            f"{format_duration(lap.get('duration_seconds'))}"
        ]
        if kind == RUNNING:
            parts.append(format_pace(lap.get("pace_seconds_per_km")))
        else:
            speed = lap.get("speed_kmh")
            if speed is not None:
                parts.append(f"{_fixed_decimal(speed, 1)} km/h")
        if lap.get("avg_hr") or lap.get("max_hr"):
            parts.append(
                f"FC {_integer(lap.get('avg_hr')) or '—'}/"
                f"{_integer(lap.get('max_hr')) or '—'}"
            )
        if lap.get("cadence") and lap.get("cadence_unit"):
            parts.append(f"{_integer(lap['cadence'])} {lap['cadence_unit']}")
        if lap.get("power_w"):
            parts.append(f"{_integer(lap['power_w'])} W")
        if (lap.get("ascent_m") not in (None, 0)) or (
            lap.get("descent_m") not in (None, 0)
        ):
            parts.append(
                f"+{_integer(lap.get('ascent_m')) or 0} / "
                f"-{_integer(lap.get('descent_m')) or 0} m"
            )
        lines.append("; ".join(part for part in parts if part))
    if len(laps) > 50:
        lines.append(f"… {len(laps) - 50} laps omitidos.")
    return lines


def _splits_block(splits: list[dict], kind: str) -> list[str]:
    if kind not in (RUNNING, CYCLING) or not splits:
        return []
    label = "Splits de 1 km:" if kind == RUNNING else "Splits de 5 km:"
    lines = ["", label]
    for split in splits[:50]:
        parts = [
            f"{split['index']}. {format_distance(split.get('distance_meters'))} en "
            f"{format_duration(split.get('duration_seconds'))}"
        ]
        if kind == RUNNING:
            parts.append(format_pace(split.get("pace_seconds_per_km")))
        else:
            if split.get("speed_kmh") is not None:
                parts.append(f"{_fixed_decimal(split['speed_kmh'], 1)} km/h")
        if split.get("avg_hr") or split.get("max_hr"):
            parts.append(
                f"FC {_integer(split.get('avg_hr')) or '—'}/"
                f"{_integer(split.get('max_hr')) or '—'}"
            )
        if split.get("cadence") and split.get("cadence_unit"):
            parts.append(f"{_integer(split['cadence'])} {split['cadence_unit']}")
        if split.get("power_w"):
            parts.append(f"{_integer(split['power_w'])} W")
        if (split.get("ascent_m") not in (None, 0)) or (
            split.get("descent_m") not in (None, 0)
        ):
            parts.append(
                f"+{_integer(split.get('ascent_m')) or 0} / "
                f"-{_integer(split.get('descent_m')) or 0} m"
            )
        lines.append("; ".join(part for part in parts if part))
    if len(splits) > 50:
        lines.append(f"… {len(splits) - 50} splits omitidos.")
    return lines


def _exercise_lines(sets: list[dict]) -> list[str]:
    work = [row for row in sets if row.get("block") == "trabajo"]
    if not work:
        return []
    groups: dict[str, list[dict]] = {}
    for row in work:
        groups.setdefault(row.get("category") or "sin categoría", []).append(row)
    lines = ["", "Ejercicios:"]
    for index, (category, rows) in enumerate(list(groups.items())[:12], start=1):
        names = {row.get("exercise") for row in rows if row.get("exercise")}
        series = len(rows)
        with_subtype = sum(1 for row in rows if row.get("exercise"))
        label = CATEGORY_ES.get(category, category)
        if len(names) == 1 and with_subtype == series:
            label += f" ({next(iter(names))})"
        elif len(names) > 1:
            label += f" (subtipos: {', '.join(sorted(names))})"
        elif with_subtype:
            subtype = next(iter(names))
            label += (
                f" ({subtype} en {with_subtype} de {series} series)"
            )
        reps = [row.get("repetitions") for row in rows]
        durations = [row.get("duration_seconds") for row in rows]
        weights = [
            row.get("weight_kg") for row in rows if row.get("weight_kg") is not None
        ]
        volume = sum(row.get("volume_kg") or 0 for row in rows)
        rests = [
            row.get("rest_after_seconds")
            for row in rows
            if row.get("rest_after_seconds") is not None
        ]
        fc_values = [
            (row.get("duration_seconds") or 0, row.get("avg_hr"))
            for row in rows
            if row.get("avg_hr") is not None
        ]
        fc_max = [row.get("max_hr") for row in rows if row.get("max_hr") is not None]

        if reps and all(value == reps[0] for value in reps) and reps[0] is not None:
            volume_text = f"{series}×{reps[0]}"
        elif any(value not in (None, 0) for value in reps):
            volume_text = (
                f"{series} series de "
                + "/".join(str(value or 0) for value in reps)
            )
        elif durations and all(value == durations[0] for value in durations):
            volume_text = f"{series}×{format_short_duration(durations[0])}"
        else:
            volume_text = f"{series} series"

        if weights:
            low, high = min(weights), max(weights)
            if low == high:
                volume_text += f" @ {_decimal(low, 1)} kg"
            else:
                volume_text += f" @ {_decimal(low, 1)}–{_decimal(high, 1)} kg"

        parts = [f"{index}. {label}: {volume_text}"]
        if volume:
            parts.append(f"{_decimal(volume, 1)} kg·rep")
        if fc_values:
            total = sum(duration for duration, _ in fc_values)
            avg = (
                round(sum(duration * value for duration, value in fc_values) / total, 1)
                if total
                else None
            )
            parts.append(
                f"FC {_decimal(avg, 1) or '—'}/"
                f"{_integer(max(fc_max)) if fc_max else '—'}"
            )
        if rests:
            parts.append(f"descanso medio {round(sum(rests) / len(rests))} s")
        lines.append("; ".join(parts) + ".")
    if len(groups) > 12:
        lines.append(f"… {len(groups) - 12} ejercicios omitidos.")
    return lines


def _instructions(kind: str) -> str:
    focus = {
        RUNNING: "esfuerzo, ejecución, qué cuidar y una recomendación concreta",
        CYCLING: "esfuerzo, ejecución, qué cuidar y una recomendación concreta",
        STRENGTH: (
            "carga y volumen, distribución de series y descansos, esfuerzo "
            "cardiovascular, qué cuidar y una recomendación concreta"
        ),
        GYM: (
            "esfuerzo cardiovascular, continuidad, qué cuidar y una recomendación "
            "concreta"
        ),
        GENERIC: "esfuerzo, ejecución, qué cuidar y una recomendación concreta",
    }[kind]
    return (
        f"Responde en español de Ecuador con tú y sin voseo, en 4 a 6 frases: "
        f"{focus}. No repitas todos los números; interpreta lo relevante. "
        "Si falta un dato, dilo. No des diagnóstico médico ni inventes datos."
    )


def build_prompt(
    activity: Activity,
    notes: list[str],
    metrics: ActivityFitMetrics | None = None,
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
    kind = sport_kind(activity, summary or {})
    detail = _detail(activity)
    structure = metrics.structure if metrics is not None else None
    lines = _common_header(activity, summary or {}, kind, detail, structure)
    if not summary:
        lines.append("Métricas FIT: no disponibles.")
    lines.extend(_laps_block(laps or [], kind))
    lines.extend(_splits_block(splits or [], kind))
    if kind == STRENGTH:
        lines.extend(_exercise_lines(sets or []))
    note_text = "\n".join(f"- {note}" for note in notes) if notes else "Sin notas."
    lines.extend(["", "Notas del usuario:", note_text, "", _instructions(kind)])
    return "\n".join(lines)
