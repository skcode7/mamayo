from __future__ import annotations

import json
from datetime import date

import pytest

from app.sports.base import FitTarget
from app.sports.coros import (
    CorosMCPDataSource,
    FitQuotaExceeded,
    McpToolCaller,
    McpUnauthorized,
)
from app.sports.parser import parse_sport_records

FIXTURE = """1. Outdoor Run — 2026-11-29
   Duration: 30:00 | Distance: 5.00 km
   Average Pace: 6:00 /km | Avg HR: 140 bpm | Calories: 300 kcal
   LabelId: 1 | SportType: 100
"""


class FakeTokens:
    def __init__(self) -> None:
        self.ensure_calls = 0
        self.refresh_calls = 0

    def ensure_valid_token(self, session) -> str:
        self.ensure_calls += 1
        return "token-1"

    def refresh_now(self, session) -> str:
        self.refresh_calls += 1
        return "token-2"


class FakeCaller:
    def __init__(self, payload: dict) -> None:
        self.payload = payload
        self.calls: list[tuple[str, dict]] = []

    async def call(self, name: str, arguments: dict) -> dict:
        self.calls.append((name, arguments))
        return self.payload


class UnauthorizedCaller:
    async def call(self, name: str, arguments: dict) -> dict:
        raise McpUnauthorized("401")


def test_fetch_activities_parses_text() -> None:
    settings = None
    tokens = FakeTokens()
    caller = FakeCaller(
        {"isError": False, "content": [{"type": "text", "text": FIXTURE}]}
    )
    source = CorosMCPDataSource(
        settings, tokens, None, caller_factory=lambda token: caller
    )

    import asyncio

    batch = asyncio.run(source.fetch_activities(date(2026, 11, 23), date(2026, 11, 29)))

    assert len(batch.records) == 1
    assert batch.records[0].distance_meters == 5000
    assert batch.skipped == 0


def test_fetch_activities_decodes_json_string() -> None:
    tokens = FakeTokens()
    caller = FakeCaller(
        {"isError": False, "content": [{"type": "text", "text": json.dumps(FIXTURE)}]}
    )
    source = CorosMCPDataSource(
        None, tokens, None, caller_factory=lambda token: caller
    )

    import asyncio

    batch = asyncio.run(source.fetch_activities(date(2026, 11, 23), date(2026, 11, 29)))

    assert len(batch.records) == 1
    assert batch.records[0].external_id == "1"


def test_retries_once_after_unauthorized() -> None:
    tokens = FakeTokens()
    seen: list[str] = []

    def factory(token: str) -> McpToolCaller:
        seen.append(token)
        if token == "token-1":
            return UnauthorizedCaller()
        return FakeCaller({"isError": False, "content": [{"type": "text", "text": FIXTURE}]})

    source = CorosMCPDataSource(None, tokens, None, caller_factory=factory)

    import asyncio

    batch = asyncio.run(source.fetch_activities(date(2026, 11, 23), date(2026, 11, 29)))

    assert len(batch.records) == 1
    assert seen == ["token-1", "token-2"]
    assert tokens.refresh_calls == 1


def test_fetch_fit_urls() -> None:
    tokens = FakeTokens()
    caller = FakeCaller(
        {
            "isError": False,
            "content": [{"type": "text", "text": "https://s3.coros.com/file.fit"}],
        }
    )
    source = CorosMCPDataSource(
        None, tokens, None, caller_factory=lambda token: caller
    )

    import asyncio

    urls = asyncio.run(source.fetch_fit_urls([FitTarget("1", 100)]))

    assert urls == {FitTarget("1", 100): "https://s3.coros.com/file.fit"}


def test_fetch_activity_detail() -> None:
    tokens = FakeTokens()
    caller = FakeCaller(
        {
            "isError": False,
            "content": [{"type": "text", "text": "Perceived Effort: Easy"}],
        }
    )
    source = CorosMCPDataSource(
        None, tokens, None, caller_factory=lambda token: caller
    )

    import asyncio

    text = asyncio.run(source.fetch_activity_detail(FitTarget("1", 100)))

    assert text == "Perceived Effort: Easy"
    assert caller.calls == [
        ("queryActivitySummary", {"labelId": "1", "sportType": 100})
    ]


def test_fetch_fitness_assessment_uses_evolab() -> None:
    tokens = FakeTokens()
    caller = FakeCaller(
        {
            "isError": False,
            "content": [{"type": "text", "text": "VO2max: 42"}],
        }
    )
    source = CorosMCPDataSource(
        None, tokens, None, caller_factory=lambda token: caller
    )

    import asyncio

    text = asyncio.run(source.fetch_fitness_assessment())

    assert text == "VO2max: 42"
    assert caller.calls == [("queryEvoLab", {"section": "overview"})]


def test_fit_quota_error() -> None:
    tokens = FakeTokens()
    caller = FakeCaller(
        {
            "isError": True,
            "content": [{"type": "text", "text": "Daily quota reached"}],
        }
    )
    source = CorosMCPDataSource(
        None, tokens, None, caller_factory=lambda token: caller
    )

    import asyncio

    with pytest.raises(FitQuotaExceeded):
        asyncio.run(source.fetch_fit_urls([FitTarget("1", 100)]))
