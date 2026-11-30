"""Parser del resumen de texto de `querySportRecords`.

COROS devuelve un bloque por actividad con campos variables según la disciplina.
Ejemplo mínimo:

    1. Outdoor Run — 2026-11-29
       Duration: 1:28:16 | Distance: 13.50 km
       Average Pace: 6:32 /km | Avg HR: 149 bpm | Calories: 1,046 kcal
       LabelId: 482099667228721251 | SportType: 100

Los campos desconocidos se ignoran y un bloque sin identificador se omite.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import UTC, date, datetime

from .base import ActivityRecord

HEADER = re.compile(
    r"^\s*\d+\.\s+(?P<sport>.+?)\s+[—–-]\s+(?P<date>\d{4}-\d{2}-\d{2})\s*$"
)
LABEL = re.compile(r"LabelId:\s*(?P<label>\d+)\s*\|\s*SportType:\s*(?P<sport>\d+)")
START = re.compile(r"startTimestamp=(?P<value>\d+)")
END = re.compile(r"endTimestamp=(?P<value>\d+)")
DURATION = re.compile(r"Duration:\s*(?P<value>\d+(?::\d+){0,2})")
DISTANCE = re.compile(r"Distance:\s*(?P<value>[\d.,]+)\s*km")
PACE = re.compile(r"Average Pace:\s*(?P<value>\d+:\d+)\s*/km")
HR = re.compile(r"Avg HR:\s*(?P<value>\d+)\s*bpm")
CALORIES = re.compile(r"(?P<value>[\d,]+)\s*kcal")
SETS = re.compile(r"Sets:\s*(?P<value>\d+)")
LOCATION = re.compile(
    r"Location:\s*(?P<value>.*?)(?=\s+(?:Start Coordinates|Time Window|Duration|LabelId):|$)"
)


@dataclass(frozen=True)
class ParseResult:
    records: list[ActivityRecord]
    skipped: int


def parse_sport_records(text: str) -> ParseResult:
    blocks = [block.strip() for block in re.split(r"\n\s*\n", text) if block.strip()]
    records: list[ActivityRecord] = []
    skipped = 0

    for block in blocks:
        first_line = block.splitlines()[0]
        header = HEADER.match(first_line)
        if header is None:
            continue

        body = " ".join(line.strip() for line in block.splitlines()[1:])
        label = LABEL.search(body)
        if label is None:
            skipped += 1
            continue

        try:
            sport_date = date.fromisoformat(header.group("date"))
        except ValueError:
            skipped += 1
            continue

        start_ts = _int_match(START, body)
        end_ts = _int_match(END, body)
        started_at = (
            datetime.fromtimestamp(start_ts, tz=UTC)
            if start_ts is not None
            else datetime(sport_date.year, sport_date.month, sport_date.day, tzinfo=UTC)
        )
        ended_at = datetime.fromtimestamp(end_ts, tz=UTC) if end_ts is not None else None

        records.append(
            ActivityRecord(
                external_id=label.group("label"),
                sport_type=int(label.group("sport")),
                sport_name=header.group("sport").strip(),
                location=_location(body),
                started_at=started_at,
                ended_at=ended_at,
                duration_seconds=_duration(body),
                distance_meters=_distance(body),
                avg_pace_seconds_per_km=_pace(body),
                avg_hr=_int_match(HR, body),
                calories=_calories(body),
                sets=_int_match(SETS, body),
            )
        )

    return ParseResult(records=records, skipped=skipped)


def _int_match(pattern: re.Pattern[str], body: str) -> int | None:
    match = pattern.search(body)
    return int(match.group("value")) if match else None


def _duration(body: str) -> int | None:
    match = DURATION.search(body)
    if match is None:
        return None
    parts = [int(part) for part in match.group("value").split(":")]
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    return parts[0]


def _distance(body: str) -> int | None:
    match = DISTANCE.search(body)
    if match is None:
        return None
    value = match.group("value").replace(",", "")
    return round(float(value) * 1000)


def _pace(body: str) -> int | None:
    match = PACE.search(body)
    if match is None:
        return None
    minutes, seconds = match.group("value").split(":")
    return int(minutes) * 60 + int(seconds)


def _calories(body: str) -> int | None:
    match = CALORIES.search(body)
    if match is None:
        return None
    return int(match.group("value").replace(",", ""))


def _location(body: str) -> str | None:
    match = LOCATION.search(body)
    if match is None:
        return None
    value = match.group("value").strip()
    return value or None
