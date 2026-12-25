from __future__ import annotations

import asyncio
import json
from datetime import date

from app.coros.mcp import McpError
from app.health.coros import CorosHealthDataSource

DAILY = """Daily Health Data — Last 3 days | Resting HR: 59 bpm | HRV Baseline: 42 ms

--- 20261129 ---
Steps: 1,000 | Calories: 100 kcal | Exercise: 30 min
Stress: Avg 40
Heart Rate: Avg 80 bpm | Min 50 bpm | Max 140 bpm
Resting Heart Rate: 55 bpm
"""

DAILY_WITHOUT_HR = """Daily Health Data — Last 3 days

--- 20261129 ---
Steps: 1,000 | Calories: 100 kcal | Exercise: 30 min
Stress: Avg 40
"""

HEART_RATE_METRIC = """Heart Rate — Last 3 days

2026-11-29:
  Average Heart Rate: 80 bpm (Min: 50, Max: 140)
  Resting Heart Rate: 55 bpm
"""

STRESS_METRIC = """Stress — Last 3 days

2026-11-29:
Average Stress: 40
"""

TEXTS = {
    "queryDailyHealthData": DAILY,
    "querySleepOverview": "2026-11-29\nSleep Score: 88\nDaily Sleep: 7h 0min\nDeep Sleep Ratio: 20%\nLight Sleep Ratio: 60%\nREM Ratio: 20%\nAwake Ratio: 0%\nAwake Time: 0 min\nNaps Total: 0 min",
    "querySleepHrv": "HRV Assessment — Last 1 days\n\n2026-11-29:\n  HRV Avg: 70 ms — Normal\n  Normal Range: 50 - 60 ms\n  Baseline: 55 ms\n\nSleep HRV Time Series\n\n2026-11-29:\n  timestamp=1, hrv=70 ms",
    "queryEvoLab": "Recovery: 80%\nLevel: Normal\nEstimated Full Recovery: 24h",
    "queryHealthCheckTimeSeries": "2026-11-29:\n  hr=60, hrv=70",
    "queryStressTimeSeries": "2026-11-29:\n  timestamp=1, stress=40",
}


class FakeCaller:
    def __init__(
        self,
        *,
        fail: str | None = None,
        texts: dict[str, str] | None = None,
    ) -> None:
        self.calls: list[tuple[str, dict]] = []
        self.fail = fail
        self.texts = {**TEXTS, **(texts or {})}

    async def call(self, name: str, arguments: dict) -> dict:
        self.calls.append((name, arguments))
        if name == self.fail:
            raise McpError("fallo")
        if name == "queryDailyHealthData":
            metric = arguments.get("metrics")
            if metric == "heartRate":
                text = HEART_RATE_METRIC
            elif metric == "stress":
                text = STRESS_METRIC
            else:
                text = self.texts[name]
        elif name == "queryEvoLab":
            text = self.texts[name]
        else:
            text = self.texts[name]
        return {
            "isError": False,
            "content": [{"type": "text", "text": json.dumps(text)}],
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
    assert batch.daily[day]["min_hr"] == 50
    assert batch.daily[day]["max_hr"] == 140
    assert batch.daily[day]["stress_avg"] == 40
    assert batch.daily[date(2026, 11, 30)]["recovery_pct"] == 80
    assert (day, "sleep_hrv") in batch.timeseries
    assert (day, "health_check") in batch.timeseries
    assert (day, "stress_timeseries") in batch.timeseries

    window_tools = {
        "querySleepOverview",
        "querySleepHrv",
        "queryHealthCheckTimeSeries",
        "queryStressTimeSeries",
    }
    for tool in window_tools:
        calls = [call for call in caller.calls if call[0] == tool]
        assert len(calls) == 5
        assert calls[0][1]["startDate"] == "20261101"
        assert calls[0][1]["endDate"] == "20261107"

    daily_calls = [call for call in caller.calls if call[0] == "queryDailyHealthData"]
    assert daily_calls == [("queryDailyHealthData", {"days": 30})]
    evo_calls = [call for call in caller.calls if call[0] == "queryEvoLab"]
    assert evo_calls == [("queryEvoLab", {"section": "recovery"})]
    assert "queryEvoLab" in batch.raw
    old_tools = {
        "queryAvgHeartRate",
        "queryRestingHeartRate",
        "queryStressLevel",
        "queryRecoveryStatus",
    }
    assert not any(call[0] in old_tools for call in caller.calls)


def test_health_requests_metrics_when_default_omits_them() -> None:
    caller = FakeCaller(
        texts={"queryDailyHealthData": DAILY_WITHOUT_HR.replace("Stress: Avg 40\n", "")}
    )
    source = CorosHealthDataSource(
        None, FakeTokens(), None, caller_factory=lambda token: caller
    )

    batch = asyncio.run(
        source.fetch_health(date(2026, 11, 29), date(2026, 11, 29))
    )

    day = date(2026, 11, 29)
    assert batch.daily[day]["avg_hr"] == 80
    assert batch.daily[day]["resting_hr"] == 55
    assert batch.daily[day]["stress_avg"] == 40
    daily_calls = [call for call in caller.calls if call[0] == "queryDailyHealthData"]
    assert daily_calls == [
        ("queryDailyHealthData", {"days": 1}),
        ("queryDailyHealthData", {"days": 1, "metrics": "heartRate"}),
        ("queryDailyHealthData", {"days": 1, "metrics": "stress"}),
    ]


def test_partial_failure_is_recorded() -> None:
    caller = FakeCaller(fail="queryEvoLab")
    source = CorosHealthDataSource(
        None, FakeTokens(), None, caller_factory=lambda token: caller
    )

    batch = asyncio.run(
        source.fetch_health(date(2026, 11, 29), date(2026, 11, 29))
    )

    assert "queryEvoLab: error de MCP" in batch.warnings
    assert batch.daily[date(2026, 11, 29)]["steps"] == 1000


def test_daily_health_failure_keeps_other_tools() -> None:
    caller = FakeCaller(fail="queryDailyHealthData")
    source = CorosHealthDataSource(
        None, FakeTokens(), None, caller_factory=lambda token: caller
    )

    batch = asyncio.run(
        source.fetch_health(date(2026, 11, 29), date(2026, 11, 29))
    )

    assert "queryDailyHealthData: error de MCP" in batch.warnings
    assert batch.daily[date(2026, 11, 29)]["recovery_pct"] == 80
    assert any(call[0] == "querySleepOverview" for call in caller.calls)
