"""Parsers de las herramientas de salud de COROS.

Las respuestas llegan como texto. Cada función devuelve un diccionario por fecha
con los campos que pudo extraer; los campos ausentes se omiten para no borrar
datos que otra herramienta ya haya cargado.
"""

from __future__ import annotations

import re
from datetime import date

DATE_HYPHEN = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")
DATE_COMPACT = re.compile(r"^\s*---\s*(\d{8})\s*---\s*$", re.MULTILINE)
DATE_LINE = re.compile(r"^\s*(\d{4}-\d{2}-\d{2}):?\s*$", re.MULTILINE)


def parse_date(value: str) -> date | None:
    value = value.strip()
    try:
        if "-" in value:
            return date.fromisoformat(value)
        return date(int(value[:4]), int(value[4:6]), int(value[6:8]))
    except (ValueError, IndexError):
        return None


def parse_int(value: str | None) -> int | None:
    if value is None:
        return None
    cleaned = re.sub(r"[^\d-]", "", value)
    return int(cleaned) if cleaned not in ("", "-") else None


def parse_minutes(value: str | None) -> int | None:
    if value is None:
        return None
    text = value.strip().lower()
    match = re.search(r"(?:(\d+)\s*h)?\s*(?:(\d+)\s*min)?", text)
    if not match or not any(match.groups()):
        return None
    hours = int(match.group(1) or 0)
    minutes = int(match.group(2) or 0)
    return hours * 60 + minutes


def merge_daily(target: dict[date, dict], day: date, values: dict) -> None:
    row = target.setdefault(day, {})
    for key, value in values.items():
        if value is not None:
            row[key] = value


def parse_daily_health(text: str) -> dict[date, dict]:
    result: dict[date, dict] = {}
    parts = re.split(r"---\s*(\d{8})\s*---", text)
    for index in range(1, len(parts) - 1, 2):
        day = parse_date(parts[index])
        if day is None:
            continue
        block = parts[index + 1]
        values = {
            "steps": _search_int(block, r"Steps:\s*([\d,]+)"),
            "calories": _search_int(block, r"Calories:\s*([\d,]+)"),
            "exercise_minutes": parse_minutes(_search(block, r"Exercise:\s*([^|\n]+)")),
            "floors": _search_int(block, r"Floors:\s*(\d+)"),
            "stress_avg": _search_int(
                block, r"(?:Average\s+)?Stress:\s*(?:Avg\s*)?(\d+)"
            ),
            "sleep_total_minutes": parse_minutes(_search(block, r"Total:\s*([^|\n]+)")),
            "sleep_deep_minutes": parse_minutes(_search(block, r"Deep:\s*([^|\n]+)")),
            "sleep_light_minutes": parse_minutes(_search(block, r"Light:\s*([^|\n]+)")),
            "sleep_rem_minutes": parse_minutes(_search(block, r"REM:\s*([^|\n]+)")),
            "sleep_awake_minutes": parse_minutes(_search(block, r"Awake:\s*([^\n]+)")),
            "sleep_hr_avg": _search_int(block, r"Sleep HR:\s*Avg\s*(\d+)"),
            "sleep_hr_min": _search_int(block, r"Sleep HR:.*?Min\s*(\d+)"),
            "sleep_hr_max": _search_int(block, r"Sleep HR:.*?Max\s*(\d+)"),
        }
        values.update(_heart_rate_values(block))
        merge_daily(result, day, values)
    return result


def parse_heart_rate_metric(text: str) -> dict[date, dict]:
    """Extrae FC promedio/mín/máx y reposo de `queryDailyHealthData`."""

    result: dict[date, dict] = {}
    blocks = date_blocks(text)
    for day, block in blocks:
        values = _heart_rate_values(block)
        if values:
            merge_daily(result, day, values)

    for day, values in parse_daily_health(text).items():
        heart = {
            key: value
            for key, value in values.items()
            if key in ("avg_hr", "min_hr", "max_hr", "resting_hr")
        }
        if heart:
            merge_daily(result, day, heart)

    resting_only = "resting" in text.lower() and not re.search(
        r"average\s+heart\s+rate|heart\s+rate\s*:\s*avg",
        text,
        re.IGNORECASE,
    )
    for match in re.finditer(r"(\d{4}-\d{2}-\d{2}):\s*([^\n]+)", text):
        day = parse_date(match.group(1))
        if day is None:
            continue
        values = _heart_rate_values(match.group(2))
        if not values:
            bpm = re.search(r"(\d+)\s*bpm", match.group(2), re.IGNORECASE)
            if bpm is None:
                continue
            if resting_only:
                values = {"resting_hr": int(bpm.group(1))}
            elif re.search(r"min|max|average|avg", match.group(2), re.IGNORECASE):
                values = {"avg_hr": int(bpm.group(1))}
                minimum = re.search(
                    r"Min:?\s*(\d+)", match.group(2), re.IGNORECASE
                )
                maximum = re.search(
                    r"Max:?\s*(\d+)", match.group(2), re.IGNORECASE
                )
                if minimum is not None:
                    values["min_hr"] = int(minimum.group(1))
                if maximum is not None:
                    values["max_hr"] = int(maximum.group(1))
        if values:
            merge_daily(result, day, values)
    return result


def _heart_rate_values(text: str) -> dict:
    values: dict = {}
    average = re.search(
        r"(?:Average\s+Heart\s+Rate|Avg\s+Heart\s+Rate|Avg\s+HR|"
        r"(?<!Resting\s)Heart\s+Rate)\s*:\s*(?:Avg\s*)?(\d+)\s*bpm([^\n]*)",
        text,
        re.IGNORECASE,
    )
    if average is None:
        average = re.search(
            r"(?:Average|Avg)\s*:\s*(\d+)\s*bpm([^\n]*)", text, re.IGNORECASE
        )
    if average is not None:
        values["avg_hr"] = int(average.group(1))
        rest = average.group(2)
        minimum = re.search(r"Min:?\s*(\d+)", rest, re.IGNORECASE)
        maximum = re.search(r"Max:?\s*(\d+)", rest, re.IGNORECASE)
        if minimum is not None:
            values["min_hr"] = int(minimum.group(1))
        if maximum is not None:
            values["max_hr"] = int(maximum.group(1))

    resting = re.search(
        r"Resting(?:\s+(?:Heart\s+Rate|HR))?\s*:\s*(?:Avg\s*)?(\d+)\s*bpm",
        text,
        re.IGNORECASE,
    )
    if resting is not None:
        values["resting_hr"] = int(resting.group(1))

    test_resting = re.search(
        r"Test\s+RHR\s*:\s*(\d+)\s*bpm", text, re.IGNORECASE
    )
    if "resting_hr" not in values and test_resting is not None:
        values["resting_hr"] = int(test_resting.group(1))
    return values


def parse_sleep_overview(text: str) -> dict[date, dict]:
    result: dict[date, dict] = {}
    for day, block in date_blocks(text):
        total = parse_minutes(_search(block, r"Daily Sleep:\s*([^(\n]+)"))
        deep_pct = _search_int(block, r"Deep Sleep Ratio:\s*(\d+)")
        light_pct = _search_int(block, r"Light Sleep Ratio:\s*(\d+)")
        rem_pct = _search_int(block, r"REM Ratio:\s*(\d+)")
        awake_pct = _search_int(block, r"Awake Ratio:\s*(\d+)")
        values = {
            "sleep_score": _search_int(block, r"Sleep Score:\s*(\d+)"),
            "sleep_total_minutes": total,
            "sleep_deep_pct": deep_pct,
            "sleep_light_pct": light_pct,
            "sleep_rem_pct": rem_pct,
            "sleep_awake_pct": awake_pct,
            "sleep_deep_minutes": _from_pct(total, deep_pct),
            "sleep_light_minutes": _from_pct(total, light_pct),
            "sleep_rem_minutes": _from_pct(total, rem_pct),
            "sleep_awake_minutes": parse_minutes(_search(block, r"Awake Time:\s*([^|\n]+)")),
            "naps_minutes": parse_minutes(_search(block, r"Naps Total:\s*([^|\n]+)")),
        }
        merge_daily(result, day, values)
    return result


def parse_resting_hr(text: str) -> dict[date, dict]:
    result: dict[date, dict] = {}
    for match in re.finditer(r"(\d{4}-\d{2}-\d{2}):\s*(\d+)\s*bpm", text):
        day = parse_date(match.group(1))
        if day:
            merge_daily(result, day, {"resting_hr": int(match.group(2))})
    return result


def parse_avg_hr(text: str) -> dict[date, dict]:
    result: dict[date, dict] = {}
    pattern = re.compile(
        r"(\d{4}-\d{2}-\d{2}):\s*(\d+)\s*bpm\s*\(Min:\s*(\d+),\s*Max:\s*(\d+)\)"
    )
    for match in pattern.finditer(text):
        day = parse_date(match.group(1))
        if day:
            merge_daily(
                result,
                day,
                {
                    "avg_hr": int(match.group(2)),
                    "min_hr": int(match.group(3)),
                    "max_hr": int(match.group(4)),
                },
            )
    return result


def parse_stress(text: str) -> dict[date, dict]:
    result: dict[date, dict] = {}
    for day, block in date_blocks(text):
        merge_daily(
            result,
            day,
            {
                "stress_avg": _search_int(
                    block, r"(?:Average\s+)?Stress:\s*(?:Avg\s*)?(\d+)"
                )
            },
        )
    return result


def parse_sleep_hrv(text: str) -> tuple[dict[date, dict], dict[date, str]]:
    assessment: dict[date, dict] = {}
    assessment_text = text.split("Sleep HRV Time Series")[0]
    for day, block in date_blocks(assessment_text):
        normal = re.search(r"Normal Range:\s*(\d+)\s*-\s*(\d+)", block)
        values = {
            "hrv_avg_ms": _search_int(block, r"HRV Avg:\s*(\d+)"),
            "hrv_baseline_ms": _search_int(block, r"Baseline:\s*(\d+)"),
            "hrv_normal_min_ms": int(normal.group(1)) if normal else None,
            "hrv_normal_max_ms": int(normal.group(2)) if normal else None,
            "hrv_status": _status(block),
        }
        merge_daily(assessment, day, values)

    timeseries: dict[date, str] = {}
    marker = "Sleep HRV Time Series"
    if marker in text:
        series_text = text.split(marker, 1)[1]
        timeseries = parse_dated_blocks(series_text)
    return assessment, timeseries


def parse_recovery(text: str) -> dict:
    return {
        "recovery_pct": _search_int(text, r"Recovery:\s*(\d+)%"),
        "recovery_level": _search(text, r"Level:\s*([^\n]+)"),
        "recovery_eta_minutes": parse_minutes(
            _search(text, r"Estimated Full Recovery:\s*([^\n]+)")
        ),
    }


def parse_dated_blocks(text: str) -> dict[date, str]:
    return {day: block for day, block in date_blocks(text)}


def date_blocks(text: str) -> list[tuple[date, str]]:
    matches = list(DATE_LINE.finditer(text))
    blocks: list[tuple[date, str]] = []
    for index, match in enumerate(matches):
        day = parse_date(match.group(1))
        if day is None:
            continue
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        blocks.append((day, text[match.start():end].strip()))
    return blocks


def _search(text: str, pattern: str) -> str | None:
    match = re.search(pattern, text)
    return match.group(1).strip() if match else None


def _search_int(text: str, pattern: str) -> int | None:
    return parse_int(_search(text, pattern))


def _from_pct(total: int | None, pct: int | None) -> int | None:
    if total is None or pct is None:
        return None
    return round(total * pct / 100)


def _status(block: str) -> str | None:
    match = re.search(r"HRV Avg:.*?—\s*([^\n]+)", block)
    return match.group(1).strip() if match else None
