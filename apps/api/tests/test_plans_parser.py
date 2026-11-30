from __future__ import annotations

from datetime import date

from app.plans.parser import parse_plan_details, parse_plan_library, parse_schedule

LIBRARY = """Training Plan Library
========================

1. P10017 [In progress] [custom]
   Plan ID: 481833966872215851
   Record role: execution
   Editable via MCP: no
   Dates: 2026-11-23 to 2027-01-22
   Weeks: 8
   Frequency: 3.0 workouts/week
   Overview: P10085
   Created: 2026-11-18 03:10:03 | Updated: 2026-11-29 22:19:27

2. P10001 [Not started] [custom]
   Plan ID: 481833879093821442
   Record role: library
   Editable via MCP: no
   Weeks: 12
   Frequency: 9.5 workouts/week
"""

SCHEDULE = """Training Schedule
========================

2026-11-23
P10573
Plan ID: 481833966872215851
idInPlan: 1
Estimated Time: 44:54

2026-12-01
P10575
Plan ID: 481833966872215851
idInPlan: 4
Estimated Time: 1:02:03
"""

DETAIL = """Training Plan Detail
========================
Plan ID: 481833966872215851
Name: P10017
Overview: P10085
Status: In progress
Type: custom
Plan Score: 79
Dates: 2026-11-23 to 2027-01-22
Weeks: 8
Editable via MCP: no

Days (dayNo 0-1)
------------------------
Day 0 - 2026-11-23
Course 1 [Completed, score 71.0]
Course: P10573
Course JSON: {"dayNo":0,"courseName":"P10573","courseDescription":"P11349","sportType":4}
Day 1 - 2026-11-24
Rest day
"""


def test_parse_plan_library() -> None:
    plans = parse_plan_library(LIBRARY)
    assert len(plans) == 2
    first = plans[0]
    assert first.external_id == "481833966872215851"
    assert first.name == "P10017"
    assert first.status == "In progress"
    assert first.record_role == "execution"
    assert first.start_date == date(2026, 11, 23)
    assert first.end_date == date(2027, 1, 22)
    assert first.weeks == 8
    assert first.frequency == 3.0


def test_parse_schedule() -> None:
    sessions = parse_schedule(SCHEDULE)
    assert len(sessions) == 2
    assert sessions[0].date == date(2026, 11, 23)
    assert sessions[0].name == "P10573"
    assert sessions[0].plan_external_id == "481833966872215851"
    assert sessions[0].id_in_plan == 1
    assert sessions[0].estimated_seconds == 44 * 60 + 54
    assert sessions[1].estimated_seconds == 1 * 3600 + 2 * 60 + 3


def test_parse_plan_details() -> None:
    detail = parse_plan_details(DETAIL)
    assert detail is not None
    assert detail.external_id == "481833966872215851"
    assert detail.name == "P10017"
    assert detail.score == 79.0
    assert detail.days_count == 2
    assert detail.workouts_count == 1
    assert detail.rest_days == 1
    course = detail.courses[0]
    assert course.date == date(2026, 11, 23)
    assert course.name == "P10573"
    assert course.sport_type == 4
    assert course.status == "Completed"
    assert course.score == 71.0
