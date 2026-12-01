from __future__ import annotations

from datetime import UTC, date, datetime, time

from app.goals.repository import WeeklyGoalRepository
from app.models import Activity, WeeklyRunningGoal


def add_activity(
    session,
    external_id: str,
    day: date,
    *,
    distance: int | None,
    sport_type: int = 100,
) -> Activity:
    row = Activity(
        external_id=external_id,
        sport_type=sport_type,
        sport_name="Outdoor Run",
        started_at=datetime.combine(day, time(hour=12), tzinfo=UTC),
        distance_meters=distance,
    )
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


def test_upsert_current_week_keeps_one_row(session) -> None:
    repo = WeeklyGoalRepository(session)
    week = date(2026, 11, 30)

    first = repo.upsert(week, 40000)
    second = repo.upsert(week, 45000)

    assert second.id == first.id
    assert second.target_distance_meters == 45000
    assert session.query(WeeklyRunningGoal).count() == 1


def test_active_goal_and_history(session) -> None:
    repo = WeeklyGoalRepository(session)
    repo.upsert(date(2026, 11, 30), 45000)
    repo.upsert(date(2026, 12, 7), 50000)

    assert session.query(WeeklyRunningGoal).count() == 2
    assert repo.get_active(date(2026, 12, 1)).target_distance_meters == 45000
    assert repo.get_active(date(2026, 12, 10)).target_distance_meters == 50000
    assert repo.get_active(date(2026, 11, 29)) is None


def test_running_distance_filters_sport_and_dates(session) -> None:
    repo = WeeklyGoalRepository(session)
    add_activity(session, "run-1", date(2026, 12, 1), distance=5000, sport_type=100)
    add_activity(session, "trail-1", date(2026, 12, 2), distance=10000, sport_type=105)
    add_activity(session, "strength-1", date(2026, 12, 1), distance=5000, sport_type=402)
    add_activity(session, "outside-1", date(2026, 11, 29), distance=7000, sport_type=100)

    assert repo.running_distance(date(2026, 11, 30), date(2026, 12, 6)) == 15000
    assert repo.running_distance(date(2026, 11, 23), date(2026, 11, 29)) == 7000
    assert repo.running_distance(date(2026, 12, 7), date(2026, 12, 13)) == 0
