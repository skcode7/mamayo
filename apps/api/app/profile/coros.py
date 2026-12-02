from __future__ import annotations

import re
from datetime import date

NUMBER = re.compile(r"-?\d+(?:[.,]\d+)?")
DURATION = re.compile(r"^(?:\d+:)?\d{1,2}:\d{2}$")
DATE = re.compile(r"(\d{4}-\d{2}-\d{2})")


def _number(value: str) -> float | None:
    match = NUMBER.search(value.replace(",", "."))
    return float(match.group(0)) if match else None


def _duration(value: str) -> int | None:
    text = value.split("/")[0].strip()
    if not DURATION.match(text):
        return None
    parts = [int(part) for part in text.split(":")]
    if len(parts) == 3:
        hours, minutes, seconds = parts
        return hours * 3600 + minutes * 60 + seconds
    minutes, seconds = parts
    return minutes * 60 + seconds


def _lines(text: str) -> dict[str, str]:
    values = {}
    for line in text.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        values[key.strip()] = value.strip()
    return values


def parse_user_info(text: str) -> dict:
    values = _lines(text)
    birth = DATE.search(values.get("Birthday", ""))
    gender = values.get("Gender")
    return {
        "nickname": values.get("Nickname") or None,
        "height_cm": _number(values.get("Height", "")),
        "weight_kg": _number(values.get("Weight", "")),
        "birth_date": date.fromisoformat(birth.group(1)) if birth else None,
        "gender": gender.strip().lower() if gender else None,
    }


def parse_fitness_assessment(text: str) -> dict:
    values = _lines(text)
    predictions = {
        "five_k": _duration(values.get("5 km Prediction", "")),
        "ten_k": _duration(values.get("10 km Prediction", "")),
        "half_marathon": _duration(values.get("Half Marathon Prediction", "")),
        "marathon": _duration(values.get("Marathon Prediction", "")),
    }
    if all(value is None for value in predictions.values()):
        predictions = {}
    running_level = _number(values.get("Running Level", ""))
    return {
        "vo2max": _number(values.get("VO2max", "")),
        "running_level": int(running_level) if running_level is not None else None,
        "threshold_pace_seconds_per_km": _duration(
            values.get("Threshold Pace", "")
        ),
        "predictions": predictions or None,
    }
