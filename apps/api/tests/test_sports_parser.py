from __future__ import annotations

from datetime import UTC, datetime

from app.sports.parser import parse_sport_records

FIXTURE = """Sport Records — 2026-11-23 to 2026-11-29 (3 records)
========================

1. Outdoor Run — 2026-11-29
   Location: Long run
   Time Window: startTimestamp=1795954532 | endTimestamp=1795960803
   Duration: 1:28:16 | Distance: 13.50 km
   Average Pace: 6:32 /km | Avg HR: 149 bpm | Calories: 1,046 kcal
   LabelId: 482099667228721251 | SportType: 100

2. Strength — 2026-11-27
   Location: Upper Body
   Time Window: startTimestamp=1795774911 | endTimestamp=1795776620
   Duration: 28:29 | Sets: 18
 | Avg HR: 94 bpm | Calories: 202 kcal
   LabelId: 482050123436687660 | SportType: 402

3. Broken — 2026-11-26
   Duration: 10:00
"""


def test_parse_running_and_strength() -> None:
    result = parse_sport_records(FIXTURE)

    assert len(result.records) == 2
    assert result.skipped == 1

    run = result.records[0]
    assert run.external_id == "482099667228721251"
    assert run.sport_type == 100
    assert run.sport_name == "Outdoor Run"
    assert run.location == "Long run"
    assert run.started_at == datetime.fromtimestamp(1795954532, tz=UTC)
    assert run.ended_at == datetime.fromtimestamp(1795960803, tz=UTC)
    assert run.duration_seconds == 1 * 3600 + 28 * 60 + 16
    assert run.distance_meters == 13500
    assert run.avg_pace_seconds_per_km == 6 * 60 + 32
    assert run.avg_hr == 149
    assert run.calories == 1046
    assert run.sets is None

    strength = result.records[1]
    assert strength.sport_type == 402
    assert strength.distance_meters is None
    assert strength.avg_pace_seconds_per_km is None
    assert strength.sets == 18
    assert strength.calories == 202


def test_parse_without_timestamps_uses_date() -> None:
    text = """1. Indoor Run — 2026-11-24
   Duration: 30:00 | Distance: 5 km
   LabelId: 1 | SportType: 101
"""
    result = parse_sport_records(text)
    assert len(result.records) == 1
    assert result.records[0].started_at.date().isoformat() == "2026-11-24"
    assert result.records[0].duration_seconds == 1800
    assert result.records[0].distance_meters == 5000


def test_parse_ignores_header_and_empty_blocks() -> None:
    result = parse_sport_records(
        "Sport Records — 2026-11-23 to 2026-11-29 (0 records)\n\n"
        "1. Broken without id — 2026-11-29\n   Duration: 10:00\n"
    )
    assert result.records == []
    assert result.skipped == 1
