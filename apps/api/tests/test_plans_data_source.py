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


class FakeCaller:
    def __init__(self, fail: str | None = None) -> None:
        self.calls: list[tuple[str, dict]] = []
        self.fail = fail

    async def call(self, name: str, arguments: dict) -> dict:
        self.calls.append((name, arguments))
        if name == self.fail:
            raise McpError("fallo")
        text = {
            "queryTrainingPlanLibrary": LIBRARY,
            "queryTrainingSchedule": SCHEDULE,
            "queryTrainingPlanDetails": DETAIL,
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
