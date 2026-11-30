from __future__ import annotations

import asyncio
import json
from datetime import date

import pytest

from app.coros.mcp import McpError, text_content
from app.health.coros import CorosHealthDataSource

TEXTS = {
    "queryDailyHealthData": "--- 20261129 ---\nSteps: 1,000 | Calories: 100 kcal | Exercise: 30 min\nStress: Avg 40",
    "querySleepOverview": "2026-11-29\nSleep Score: 88\nDaily Sleep: 7h 0min\nDeep Sleep Ratio: 20%\nLight Sleep Ratio: 60%\nREM Ratio: 20%\nAwake Ratio: 0%\nAwake Time: 0 min\nNaps Total: 0 min",
    "querySleepHrv": "HRV Assessment — Last 1 days\n\n2026-11-29:\n  HRV Avg: 70 ms — Normal\n  Normal Range: 50 - 60 ms\n  Baseline: 55 ms\n\nSleep HRV Time Series\n\n2026-11-29:\n  timestamp=1, hrv=70 ms",
    "queryAvgHeartRate": "2026-11-29: 80 bpm (Min: 50, Max: 140)",
    "queryRestingHeartRate": "2026-11-29: 55 bpm",
    "queryStressLevel": "2026-11-29:\nAverage Stress: 40",
    "queryRecoveryStatus": "Recovery: 80%\nLevel: Normal\nEstimated Full Recovery: 24h",
    "queryHealthCheckTimeSeries": "2026-11-29:\n  hr=60, hrv=70",
    "queryStressTimeSeries": "2026-11-29:\n  timestamp=1, stress=40",
}


class FakeCaller:
    def __init__(self, *, fail: str | None = None) -> None:
        self.calls: list[tuple[str, dict]] = []
        self.fail = fail

    async def call(self, name: str, arguments: dict) -> dict:
        self.calls.append((name, arguments))
        if name == self.fail:
            raise McpError("fallo")
        return {
            "isError": False,
            "content": [{"type": "text", "text": json.dumps(TEXTS[name])}],
        }


class FakeTokens:
    def ensure_valid_token(self, session) -> str:
        return "token"

    def refresh_now(self, session) -> str:
        return "token-2"


def test_fetch_health_merges_and_windows() -> None:
    caller = FakeCaller()
    source = CorosHealthDataSource(
        None, FakeTokens(), None, caller_factory=lambda token: caller
    )

    batch = asyncio.run(
        source.fetch_health(date(2026, 11, 1), date(2026, 11, 30))
    )

    day = date(2026, 11, 29)
    assert batch.daily[day]["steps"] == 1000
    assert batch.daily[day]["sleep_score"] == 88
    assert batch.daily[day]["hrv_avg_ms"] == 70
    assert batch.daily[day]["resting_hr"] == 55
    assert batch.daily[day]["avg_hr"] == 80
    assert batch.daily[day]["stress_avg"] == 40
    assert batch.daily[date(2026, 11, 30)]["recovery_pct"] == 80
    assert (day, "sleep_hrv") in batch.timeseries
    assert (day, "health_check") in batch.timeseries
    assert (day, "stress_timeseries") in batch.timeseries

    window_tools = {
        "querySleepOverview",
        "querySleepHrv",
        "queryAvgHeartRate",
        "queryHealthCheckTimeSeries",
        "queryStressTimeSeries",
    }
    for tool in window_tools:
        calls = [call for call in caller.calls if call[0] == tool]
        assert len(calls) == 5
        assert calls[0][1]["startDate"] == "20261101"
        assert calls[0][1]["endDate"] == "20261107"

    assert len([call for call in caller.calls if call[0] == "queryDailyHealthData"]) == 1


def test_partial_failure_is_recorded() -> None:
    caller = FakeCaller(fail="queryStressLevel")
    source = CorosHealthDataSource(
        None, FakeTokens(), None, caller_factory=lambda token: caller
    )

    batch = asyncio.run(
        source.fetch_health(date(2026, 11, 29), date(2026, 11, 29))
    )

    assert batch.warnings
    assert batch.daily[date(2026, 11, 29)]["steps"] == 1000
