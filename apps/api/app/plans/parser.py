from __future__ import annotations

import json
import re
from datetime import date

from .base import PlanCourse, PlanDetail, PlanRecord, ScheduleRecord

PLAN_HEADER = re.compile(
    r"^\s*\d+\.\s+(?P<name>\S+)\s+\[(?P<status>[^\]]+)\]\s+\[(?P<type>[^\]]+)\]",
    re.MULTILINE,
)
DATE_RANGE = re.compile(
    r"Dates:\s*(?P<start>\d{4}-\d{2}-\d{2})\s+to\s+(?P<end>\d{4}-\d{2}-\d{2})"
)
DAY_HEADER = re.compile(r"^Day\s+(\d+)\s+-\s+(\d{4}-\d{2}-\d{2})\s*$", re.MULTILINE)
SCHEDULE_DATE = re.compile(r"^\s*(\d{4}-\d{2}-\d{2})\s*$", re.MULTILINE)


def parse_plan_library(text: str) -> list[PlanRecord]:
    plans: list[PlanRecord] = []
    for block in _blocks(text):
        header = PLAN_HEADER.search(block)
        if header is None:
            continue
        plan_id = _search(block, r"Plan ID:\s*(\d+)")
        if not plan_id:
            continue
        dates = DATE_RANGE.search(block)
        plans.append(
            PlanRecord(
                external_id=plan_id,
                name=header.group("name"),
                status=header.group("status").strip(),
                plan_type=header.group("type").strip(),
                record_role=_search(block, r"Record role:\s*(\w+)") or "unknown",
                editable=(_search(block, r"Editable via MCP:\s*(\w+)") or "no").lower()
                == "yes",
                overview=_search(block, r"Overview:\s*(\S+)"),
                start_date=_date(dates.group("start")) if dates else None,
                end_date=_date(dates.group("end")) if dates else None,
                weeks=_int(_search(block, r"Weeks:\s*(\d+)")),
                frequency=_float(_search(block, r"Frequency:\s*([\d.]+)")),
            )
        )
    return plans


def parse_schedule(text: str) -> list[ScheduleRecord]:
    sessions: list[ScheduleRecord] = []
    for block in _blocks(text):
        match = SCHEDULE_DATE.search(block)
        if match is None:
            continue
        day = _date(match.group(1))
        if day is None:
            continue
        lines = [
            line.strip()
            for line in block.splitlines()[1:]
            if line.strip()
        ]
        name = next(
            (
                line
                for line in lines
                if not line.startswith(
                    ("Plan ID:", "idInPlan:", "Estimated Time:", "Standalone workout")
                )
            ),
            "Standalone",
        )
        sessions.append(
            ScheduleRecord(
                date=day,
                name=name,
                plan_external_id=_search(block, r"Plan ID:\s*(\d+)"),
                id_in_plan=_int(_search(block, r"idInPlan:\s*(\d+)")),
                estimated_seconds=_time(_search(block, r"Estimated Time:\s*([\d:]+)")),
            )
        )
    return sessions


def parse_plan_details(text: str) -> PlanDetail | None:
    plan_id = _search(text, r"Plan ID:\s*(\d+)")
    if not plan_id:
        return None
    dates = DATE_RANGE.search(text)
    day_matches = list(DAY_HEADER.finditer(text))
    courses: list[PlanCourse] = []
    rest_days = 0

    for index, match in enumerate(day_matches):
        end = day_matches[index + 1].start() if index + 1 < len(day_matches) else len(text)
        block = text[match.start():end]
        if "Rest day" in block:
            rest_days += 1
            continue
        names = re.findall(r"Course:\s*(\S+)", block)
        jsons = re.findall(r"Course JSON:\s*(\{.*\})", block)
        statuses = re.findall(r"Course\s+\d+\s+\[([^\]]+)\]", block)
        for position, name in enumerate(names):
            course_json = _json_at(jsons, position)
            status_text = _at(statuses, position)
            courses.append(
                PlanCourse(
                    date=_date(match.group(2)) or date.today(),
                    day_no=int(match.group(1)),
                    name=name,
                    sport_type=course_json.get("sportType"),
                    status=_status(status_text),
                    score=_score(status_text),
                    structure=course_json or None,
                )
            )

    return PlanDetail(
        external_id=plan_id,
        name=_search(text, r"Name:\s*(\S+)") or plan_id,
        status=_search(text, r"Status:\s*([^\n]+)"),
        plan_type=_search(text, r"Type:\s*([^\n]+)"),
        overview=_search(text, r"Overview:\s*(\S+)"),
        start_date=_date(dates.group("start")) if dates else None,
        end_date=_date(dates.group("end")) if dates else None,
        weeks=_int(_search(text, r"Weeks:\s*(\d+)")),
        editable=(_search(text, r"Editable via MCP:\s*(\w+)") or "no").lower() == "yes",
        score=_float(_search(text, r"Plan Score:\s*([\d.]+)")),
        days_count=len(day_matches),
        workouts_count=len(courses),
        rest_days=rest_days,
        courses=courses,
    )


def parse_course_json(text: str) -> dict | None:
    """Extrae el objeto después de `Course JSON:` contando llaves."""

    marker = "Course JSON:"
    marker_at = text.find(marker)
    if marker_at == -1:
        return None
    start = text.find("{", marker_at + len(marker))
    if start == -1:
        return None
    depth = 0
    in_string = False
    escaped = False
    for index in range(start, len(text)):
        char = text[index]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                try:
                    value = json.loads(text[start : index + 1])
                except ValueError:
                    return None
                return value if isinstance(value, dict) else None
    return None


def _blocks(text: str) -> list[str]:
    return [block.strip() for block in re.split(r"\n\s*\n", text) if block.strip()]


def _search(text: str, pattern: str) -> str | None:
    match = re.search(pattern, text)
    return match.group(1).strip() if match else None


def _date(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def _int(value: str | None) -> int | None:
    return int(value) if value and value.isdigit() else None


def _float(value: str | None) -> float | None:
    try:
        return float(value) if value is not None else None
    except ValueError:
        return None


def _time(value: str | None) -> int | None:
    if not value:
        return None
    parts = [int(part) for part in value.split(":")]
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    return parts[0]


def _at(values: list[str], index: int) -> str | None:
    return values[index] if index < len(values) else None


def _json_at(values: list[str], index: int) -> dict:
    if index >= len(values):
        return {}
    try:
        value = json.loads(values[index])
    except ValueError:
        return {}
    return value if isinstance(value, dict) else {}


def _status(value: str | None) -> str | None:
    return value.split(",")[0].strip() if value else None


def _score(value: str | None) -> float | None:
    if not value:
        return None
    match = re.search(r"score\s+([\d.]+)", value)
    return float(match.group(1)) if match else None
