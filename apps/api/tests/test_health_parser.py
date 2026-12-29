from __future__ import annotations

from datetime import date

from app.health.parser import (
    parse_avg_hr,
    parse_daily_health,
    parse_heart_rate_metric,
    parse_recovery,
    parse_resting_hr,
    parse_sleep_hrv,
    parse_sleep_overview,
    parse_stress,
)

DAILY = """Daily Health Data — Last 3 days | Resting HR: 59 bpm | HRV Baseline: 42 ms
Note: sleep entries are dated by their wake-up day.

--- 20261127 ---
Steps: 8,319 | Calories: 750 kcal | Exercise: 39 min
Stress: Avg 37
Heart Rate: Avg 82 bpm | Min 52 bpm | Max 141 bpm
Resting Heart Rate: 57 bpm
Sleep Summary:
  Total: 7h 12min | Deep: 1h 20min | Light: 4h 21min | REM: 1h 23min | Awake: 8 min
  Sleep HR: Avg 61 bpm | Min 51 bpm | Max 79 bpm
"""

DAILY_CURRENT_FORMAT = """Daily Health Data — Last 1 days | Resting HR (current): 55 bpm
Note: sleep entries are dated by their wake-up day.

--- 20261201 ---
Steps: 1,234 | Calories: 210 kcal | Exercise: 17 min
Average Stress: 24
Relaxed: 20 | Low: 30 | Medium: 30 | High: 20
Heart Rate: Avg 76 bpm | Min 45 bpm | Max 132 bpm
Test RHR: 53 bpm
Sleep Summary:
  Total: 7h 0min | Deep: 1h 15min | Light: 4h 20min | REM: 1h 20min | Awake: 5 min
  Sleep HR: Avg 60 bpm | Min 48 bpm | Max 75 bpm
"""

HEART_RATE_METRIC = """Heart Rate — Last 3 days

2026-11-27:
  Average Heart Rate: 82 bpm (Min: 52, Max: 141)
  Resting Heart Rate: 57 bpm
"""

SLEEP = """Sleep Overview
========================
Note: each record below is dated by its wake-up day.

2026-11-27
Sleep Score: 88
Daily Sleep: 7h 4min (incl. naps)
Main Sleep (asleep): 7h 4min
Deep Sleep Ratio: 19%
Light Sleep Ratio: 60%
REM Ratio: 19%
Awake Ratio: 2%
Awake Time: 8 min
Naps Total: 0 min
"""

HRV = """Sleep HRV — 2026-11-27 to 2026-11-29
========================
HRV Assessment — Last 3 days
========================

2026-11-29:
  HRV Avg: 74 ms — Above normal
  Normal Range: 49 - 63 ms
  Baseline: 56 ms

Sleep HRV Time Series — Last 3 days
========================

2026-11-29:
  timestamp=1, hrv=74 ms
  timestamp=2, hrv=70 ms
"""


def test_parse_daily_health() -> None:
    result = parse_daily_health(DAILY)[date(2026, 11, 27)]
    assert result["steps"] == 8319
    assert result["calories"] == 750
    assert result["exercise_minutes"] == 39
    assert result["stress_avg"] == 37
    assert result["avg_hr"] == 82
    assert result["min_hr"] == 52
    assert result["max_hr"] == 141
    assert result["resting_hr"] == 57
    assert result["sleep_total_minutes"] == 7 * 60 + 12
    assert result["sleep_deep_minutes"] == 80
    assert result["sleep_hr_avg"] == 61
    assert result["sleep_hr_min"] == 51
    assert result["sleep_hr_max"] == 79


def test_parse_daily_health_current_mcp_format() -> None:
    result = parse_daily_health(DAILY_CURRENT_FORMAT)[date(2026, 12, 1)]

    assert result["avg_hr"] == 76
    assert result["min_hr"] == 45
    assert result["max_hr"] == 132
    assert result["resting_hr"] == 53
    assert result["stress_avg"] == 24


def test_parse_sleep_overview() -> None:
    result = parse_sleep_overview(SLEEP)[date(2026, 11, 27)]
    assert result["sleep_score"] == 88
    assert result["sleep_total_minutes"] == 7 * 60 + 4
    assert result["sleep_deep_pct"] == 19
    assert result["sleep_deep_minutes"] == round((7 * 60 + 4) * 0.19)
    assert result["naps_minutes"] == 0


def test_parse_sleep_hrv() -> None:
    assessment, series = parse_sleep_hrv(HRV)
    row = assessment[date(2026, 11, 29)]
    assert row["hrv_avg_ms"] == 74
    assert row["hrv_baseline_ms"] == 56
    assert row["hrv_normal_min_ms"] == 49
    assert row["hrv_normal_max_ms"] == 63
    assert row["hrv_status"] == "Above normal"
    assert "timestamp=1" in series[date(2026, 11, 29)]


def test_parse_sleep_hrv_multiple_blocks() -> None:
    text = """HRV Assessment — Last 2 days
========================

2026-11-29:
  HRV Avg: 74 ms — Above normal
  Normal Range: 49 - 63 ms
  Baseline: 56 ms
2026-11-28:
  HRV Avg: 68 ms — Above normal
  Normal Range: 49 - 61 ms
  Baseline: 55 ms

Sleep HRV Time Series — Last 2 days
========================

2026-11-29:
  timestamp=1, hrv=74 ms
2026-11-28:
  timestamp=2, hrv=68 ms
"""
    assessment, series = parse_sleep_hrv(text)
    assert set(assessment) == {date(2026, 11, 29), date(2026, 11, 28)}
    assert assessment[date(2026, 11, 28)]["hrv_avg_ms"] == 68
    assert set(series) == {date(2026, 11, 29), date(2026, 11, 28)}


def test_parse_hr_and_stress() -> None:
    resting = parse_resting_hr("2026-11-29: 57 bpm\n2026-11-28: 58 bpm")
    assert resting[date(2026, 11, 29)]["resting_hr"] == 57

    avg = parse_avg_hr("2026-11-29: 87 bpm (Min: 47, Max: 162)")
    assert avg[date(2026, 11, 29)] == {"avg_hr": 87, "min_hr": 47, "max_hr": 162}

    stress = parse_stress("2026-11-29:\nAverage Stress: 46\n")
    assert stress[date(2026, 11, 29)]["stress_avg"] == 46


def test_heart_rate_parser_does_not_confuse_resting_with_average() -> None:
    result = parse_daily_health(
        "--- 20261127 ---\nResting Heart Rate: 57 bpm\n"
    )[date(2026, 11, 27)]
    assert result["resting_hr"] == 57
    assert "avg_hr" not in result


def test_parse_heart_rate_metric() -> None:
    result = parse_heart_rate_metric(HEART_RATE_METRIC)[date(2026, 11, 27)]
    assert result == {
        "avg_hr": 82,
        "min_hr": 52,
        "max_hr": 141,
        "resting_hr": 57,
    }

    inline = parse_heart_rate_metric(
        "Heart Rate — Last 2 days\n2026-11-29: 80 bpm (Min: 50, Max: 140)\n"
    )
    assert inline[date(2026, 11, 29)] == {
        "avg_hr": 80,
        "min_hr": 50,
        "max_hr": 140,
    }

    resting = parse_heart_rate_metric(
        "Resting Heart Rate — Last 2 days\n2026-11-29: 55 bpm\n"
    )
    assert resting[date(2026, 11, 29)] == {"resting_hr": 55}


def test_parse_recovery() -> None:
    result = parse_recovery(
        "Recovery Status\n\nRecovery: 84%\nLevel: Normal\nEstimated Full Recovery: 27h"
    )
    assert result["recovery_pct"] == 84
    assert result["recovery_level"] == "Normal"
    assert result["recovery_eta_minutes"] == 27 * 60
