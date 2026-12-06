from __future__ import annotations

import asyncio
import json
from datetime import date

from app.coros.mcp import McpError
from app.plans.coros import CorosPlanDataSource

LIBRARY = """1. P10017 [In progress] [custom]
   Plan ID: 481833966872215851
   Record role: execution
   Editable via MCP: no
   Dates: 2026-11-23 to 2027-01-22
   Weeks: 8
   Frequency: 3.0 workouts/week
   Overview: P10085
"""
SCHEDULE = """2026-11-23
P10573
Plan ID: 481833966872215851
idInPlan: 1
Estimated Time: 44:54
"""
DETAIL = """Plan ID: 481833966872215851
Name: P10017
Status: In progress
Type: custom
Plan Score: 79
Dates: 2026-11-23 to 2027-01-22
Weeks: 8
Editable via MCP: no

Day 0 - 2026-11-23
Course 1 [Completed, score 71.0]
Course: P10573
Course JSON: {"dayNo":0,"courseName":"P10573","sportType":4}
Day 1 - 2026-11-24
Rest day
"""

STANDALONE_SCHEDULE = """2026-12-06
Trote suave
Standalone workout (scheduled from the workout library)
idInPlan: 7
Estimated Time: 50:00
"""

STANDALONE_DETAIL = """Scheduled Workout
=================
idInPlan: 7
Sport: Running
Course JSON: {"sportType":1,"courseName":"Trote suave","sections":[{"sectionType":1,"targetType":2,"targetValue":600},{"sectionType":2,"targetType":1,"targetValue":7000},{"sectionType":4,"targetType":2,"targetValue":600}]}
"""

STANDALONE_STRENGTH_DETAIL = """Scheduled Workout
=================
idInPlan: 7
Course JSON: {"sportType":4,"courseName":"Fuerza","sections":[]}
"""


class FakeCaller:
    def __init__(
        self,
        fail: str | None = None,
        *,
        schedule: str = SCHEDULE,
        standalone_detail: str = STANDALONE_DETAIL,
    ) -> None:
        self.calls: list[tuple[str, dict]] = []
        self.fail = fail
        self.schedule = schedule
        self.standalone_detail = standalone_detail

    async def call(self, name: str, arguments: dict) -> dict:
        self.calls.append((name, arguments))
        if name == self.fail:
            raise McpError("fallo")
        text = {
            "queryTrainingPlanLibrary": LIBRARY,
            "queryTrainingSchedule": self.schedule,
            "queryTrainingPlanDetails": DETAIL,
            "queryScheduledWorkoutDetails": self.standalone_detail,
        }[name]
        return {
            "isError": False,
            "content": [{"type": "text", "text": json.dumps(text)}],
        }


class FakeTokens:
    def ensure_valid_token(self, session) -> str:
        return "token"

    def refresh_now(self, session) -> str:
        return "token-2"


def test_fetch_plans_parses_and_windows() -> None:
    caller = FakeCaller()
    source = CorosPlanDataSource(
        None, FakeTokens(), None, caller_factory=lambda token: caller
    )

    batch = asyncio.run(
        source.fetch_plans(date(2026, 11, 23), date(2026, 12, 20))
    )

    assert len(batch.plans) == 1
    assert len(batch.sessions) == 1
    assert len(batch.details) == 1
    assert batch.details[0].workouts_count == 1
    detail_calls = [call for call in caller.calls if call[0] == "queryTrainingPlanDetails"]
    assert len(detail_calls) == 1
    assert detail_calls[0][1]["planId"] == "481833966872215851"
    assert detail_calls[0][1]["startDay"] == "20261123"


def test_partial_detail_failure_is_recorded() -> None:
    caller = FakeCaller(fail="queryTrainingPlanDetails")
    source = CorosPlanDataSource(
        None, FakeTokens(), None, caller_factory=lambda token: caller
    )

    batch = asyncio.run(
        source.fetch_plans(date(2026, 11, 23), date(2026, 12, 20))
    )

    assert batch.plans
    assert batch.warnings


def test_fetch_plans_enriches_standalone_workout() -> None:
    caller = FakeCaller(schedule=STANDALONE_SCHEDULE)
    source = CorosPlanDataSource(
        None, FakeTokens(), None, caller_factory=lambda token: caller
    )

    batch = asyncio.run(
        source.fetch_plans(date(2026, 12, 6), date(2026, 12, 6))
    )

    assert len(batch.sessions) == 1
    session = batch.sessions[0]
    assert session.sport_type == 1
    assert session.structure is not None
    assert session.structure["sections"][0]["targetValue"] == 600
    calls = [
        call for call in caller.calls if call[0] == "queryScheduledWorkoutDetails"
    ]
    assert calls == [
        ("queryScheduledWorkoutDetails", {"date": "20261206", "idInPlan": "7"})
    ]


def test_standalone_without_json_keeps_session_without_structure() -> None:
    caller = FakeCaller(
        schedule=STANDALONE_SCHEDULE,
        standalone_detail="Scheduled Workout\nidInPlan: 7\nNo course",
    )
    source = CorosPlanDataSource(
        None, FakeTokens(), None, caller_factory=lambda token: caller
    )

    batch = asyncio.run(
        source.fetch_plans(date(2026, 12, 6), date(2026, 12, 6))
    )

    assert len(batch.sessions) == 1
    assert batch.sessions[0].structure is None
    assert batch.sessions[0].sport_type is None


def test_standalone_unsupported_sport_keeps_session_without_structure() -> None:
    caller = FakeCaller(
        schedule=STANDALONE_SCHEDULE,
        standalone_detail=STANDALONE_STRENGTH_DETAIL,
    )
    source = CorosPlanDataSource(
        None, FakeTokens(), None, caller_factory=lambda token: caller
    )

    batch = asyncio.run(
        source.fetch_plans(date(2026, 12, 6), date(2026, 12, 6))
    )

    assert len(batch.sessions) == 1
    assert batch.sessions[0].structure is None
    assert batch.sessions[0].sport_type is None


def test_standalone_detail_failure_is_recorded() -> None:
    caller = FakeCaller(
        fail="queryScheduledWorkoutDetails", schedule=STANDALONE_SCHEDULE
    )
    source = CorosPlanDataSource(
        None, FakeTokens(), None, caller_factory=lambda token: caller
    )

    batch = asyncio.run(
        source.fetch_plans(date(2026, 12, 6), date(2026, 12, 6))
    )

    assert len(batch.sessions) == 1
    assert batch.sessions[0].structure is None
    assert any("queryScheduledWorkoutDetails" in warning for warning in batch.warnings)
