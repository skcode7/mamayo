from __future__ import annotations

import csv
import io
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date


@dataclass(frozen=True)
class CompetitionInput:
    date: date
    name: str
    normalized_name: str
    discipline: str
    distance_meters: int | None
    official_time_seconds: int | None
    pace_seconds_per_km: int | None
    overall_position: int | None
    category_position: int | None
    category: str | None
    location: str | None
    event_url: str | None
    notes: str | None


@dataclass(frozen=True)
class CsvError:
    line: int
    message: str


@dataclass
class CsvParseResult:
    rows: list[CompetitionInput] = field(default_factory=list)
    errors: list[CsvError] = field(default_factory=list)


REQUIRED = {"date", "name"}


def normalize_name(value: str) -> str:
    decomposed = unicodedata.normalize("NFKD", value)
    ascii_value = "".join(char for char in decomposed if not unicodedata.combining(char))
    return re.sub(r"\s+", " ", ascii_value.strip().lower())


def parse_csv(content: bytes | str) -> CsvParseResult:
    text = content.decode("utf-8-sig") if isinstance(content, bytes) else content
    reader = csv.DictReader(io.StringIO(text))
    result = CsvParseResult()
    if reader.fieldnames is None:
        result.errors.append(CsvError(1, "El CSV no tiene encabezados."))
        return result
    headers = {header.strip().lower() for header in reader.fieldnames if header}
    missing = REQUIRED - headers
    if missing:
        result.errors.append(
            CsvError(1, f"Faltan columnas obligatorias: {', '.join(sorted(missing))}.")
        )
        return result

    for line, raw in enumerate(reader, start=2):
        row = {(key or "").strip().lower(): (value or "").strip() for key, value in raw.items()}
        try:
            result.rows.append(_parse_row(row))
        except ValueError as exc:
            result.errors.append(CsvError(line, str(exc)))
    return result


def _parse_row(row: dict[str, str]) -> CompetitionInput:
    name = row.get("name", "")
    if not name:
        raise ValueError("Falta el nombre.")
    try:
        day = date.fromisoformat(row.get("date", ""))
    except ValueError as exc:
        raise ValueError("Fecha inválida; usar YYYY-MM-DD.") from exc

    distance = _distance(row.get("distance_km"))
    official_time = _time(row.get("time"))
    pace = _time(row.get("pace"))
    if pace is None and official_time is not None and distance:
        pace = round(official_time / (distance / 1000))

    return CompetitionInput(
        date=day,
        name=name,
        normalized_name=normalize_name(name),
        discipline=row.get("discipline") or "running",
        distance_meters=distance,
        official_time_seconds=official_time,
        pace_seconds_per_km=pace,
        overall_position=_int(row.get("overall_position"), "puesto general"),
        category_position=_int(row.get("category_position"), "puesto de categoría"),
        category=row.get("category") or None,
        location=row.get("location") or None,
        event_url=row.get("event_url") or None,
        notes=row.get("notes") or None,
    )


def _distance(value: str | None) -> int | None:
    if not value:
        return None
    try:
        return round(float(value.replace(",", ".")) * 1000)
    except ValueError as exc:
        raise ValueError("Distancia inválida.") from exc


def _time(value: str | None) -> int | None:
    if not value:
        return None
    if not re.fullmatch(r"\d+(?::\d{2}){0,2}", value):
        raise ValueError("Tiempo inválido; usar H:MM:SS o MM:SS.")
    parts = [int(part) for part in value.split(":")]
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    return parts[0]


def _int(value: str | None, label: str) -> int | None:
    if not value:
        return None
    try:
        return int(value)
    except ValueError as exc:
        raise ValueError(f"{label} inválido.") from exc
