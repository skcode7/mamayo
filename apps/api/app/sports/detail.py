"""Parseo del detalle de COROS (`queryActivitySummary`).

COROS devuelve texto con líneas `Clave: valor`. El parser normaliza solo los campos
que no vienen en el FIT; el texto original se conserva aparte para trazabilidad.
"""

from __future__ import annotations

import re

from ..time import utcnow

NUMBER = re.compile(r"-?\d+(?:[.,]\d+)?")
DURATION = re.compile(r"^(?:\d+:)?\d{1,2}:\d{2}$")
ELEVATION = re.compile(
    r"(?P<gain>\d+(?:[.,]\d+)?)\s*m\s*/\s*(?P<loss>\d+(?:[.,]\d+)?)\s*m",
    re.IGNORECASE,
)


def _number(value: str) -> float | None:
    match = NUMBER.search(value.replace(",", "."))
    if match is None:
        return None
    return float(match.group(0))


def _integer(value: str) -> int | None:
    number = _number(value)
    return int(round(number)) if number is not None else None


def _duration(value: str) -> int | None:
    text = value.strip()
    if not DURATION.match(text):
        return None
    parts = [int(part) for part in text.split(":")]
    if len(parts) == 3:
        hours, minutes, seconds = parts
        return hours * 3600 + minutes * 60 + seconds
    minutes, seconds = parts
    return minutes * 60 + seconds


def _pace(value: str) -> int | None:
    return _duration(value.split("/")[0].strip())


def _distance_meters(value: str) -> int | None:
    number = _number(value)
    return int(round(number * 1000)) if number is not None else None


def _stride_meters(value: str) -> float | None:
    number = _number(value)
    return round(number, 3) if number is not None else None


def _temperature(value: str) -> float | None:
    number = _number(value)
    return number


def parse_activity_detail(text: str) -> dict:
    """Convierte el texto de `queryActivitySummary` en un diccionario normalizado."""

    raw_lines = {}
    for line in text.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        raw_lines[key.strip()] = value.strip()

    elevation = ELEVATION.search(raw_lines.get("Elevation Gain / Loss", ""))
    parsed = {
        "workout_time_seconds": _duration(
            raw_lines.get("Workout Time", "")
        ),
        "total_time_seconds": _duration(raw_lines.get("Total Time", "")),
        "distance_meters": _distance_meters(raw_lines.get("Distance", "")),
        "average_pace_seconds_per_km": _pace(
            raw_lines.get("Average Pace", "")
        ),
        "moving_average_pace_seconds_per_km": _pace(
            raw_lines.get("Moving Average Pace", "")
        ),
        "adjusted_pace_seconds_per_km": _pace(
            raw_lines.get("Adjusted Pace", "")
        ),
        "best_kilometer_seconds_per_km": _pace(
            raw_lines.get("Best Kilometer", "")
        ),
        "average_hr": _integer(raw_lines.get("Average Heart Rate", "")),
        "average_cadence": _integer(raw_lines.get("Average Cadence", "")),
        "average_stride_m": _stride_meters(
            raw_lines.get("Average Stride Length", "")
        ),
        "average_power_w": _integer(raw_lines.get("Average Power", "")),
        "elevation_gain_m": (
            _integer(elevation.group("gain")) if elevation else None
        ),
        "elevation_loss_m": (
            _integer(elevation.group("loss")) if elevation else None
        ),
        "calories": _integer(raw_lines.get("Calories", "")),
        "sets": _integer(raw_lines.get("Sets", "")),
        "training_load": _number(raw_lines.get("Training Load", "")),
        "aerobic_te": _number(raw_lines.get("Aerobic TE", "")),
        "anaerobic_te": _number(raw_lines.get("Anaerobic TE", "")),
        "training_focus": raw_lines.get("Training Focus") or None,
        "performance": raw_lines.get("Performance") or None,
        "perceived_effort": raw_lines.get("Perceived Effort") or None,
        "average_temperature_c": _temperature(
            raw_lines.get("Average Temperature", "")
        ),
    }
    return parsed


def detail_payload(text: str) -> dict:
    """Devuelve el bloque persistido en `activities.coros_detail`."""

    return {
        "parsed": parse_activity_detail(text),
        "raw": text,
        "fetched_at": utcnow().isoformat(),
    }
