from __future__ import annotations

from datetime import date

from sqlalchemy import select

from app.health.repository import HealthRepository
from app.models import HealthTimeseries


def test_upsert_daily_preserves_existing_fields(session) -> None:
    repo = HealthRepository(session)
    day = date(2026, 11, 29)

    first, created = repo.upsert_daily(day, {"steps": 1000, "sleep_score": None})
    assert created is True
    assert first.steps == 1000

    second, created_again = repo.upsert_daily(day, {"sleep_score": 88})
    assert created_again is False
    assert second.steps == 1000
    assert second.sleep_score == 88


def test_list_daily_and_hrv(session) -> None:
    repo = HealthRepository(session)
    repo.upsert_daily(date(2026, 11, 29), {"steps": 1000, "hrv_avg_ms": 70})
    repo.upsert_daily(date(2026, 11, 28), {"steps": 2000})

    rows, total = repo.list_daily(limit=10, offset=0)
    assert total == 2
    assert rows[0].date == date(2026, 11, 29)

    rows, total = repo.list_daily(limit=10, offset=0, hrv_only=True)
    assert total == 1
    assert rows[0].hrv_avg_ms == 70


def test_timeseries_upsert(session) -> None:
    repo = HealthRepository(session)
    day = date(2026, 11, 29)

    repo.upsert_timeseries(day, "sleep_hrv", {"text": "a"})
    repo.upsert_timeseries(day, "sleep_hrv", {"text": "b"})

    rows = session.scalars(select(HealthTimeseries)).all()
    assert len(rows) == 1
    assert rows[0].payload == {"text": "b"}
