from __future__ import annotations

from datetime import UTC, date, datetime, time

from app.goals.service import WeeklyGoalService
from app.models import Activity, UserProfile, WeeklyRunningGoal


def add_activity(
    session,
    external_id: str,
    day: date,
    *,
    distance: int,
    sport_type: int = 100,
) -> None:
    session.add(
        Activity(
            external_id=external_id,
            sport_type=sport_type,
            sport_name="Outdoor Run",
            started_at=datetime.combine(day, time(hour=12), tzinfo=UTC),
            distance_meters=distance,
        )
    )
    session.commit()


def test_progress_uses_profile_local_date_after_midnight_utc(
    session, monkeypatch
) -> None:
    session.add(UserProfile(nickname="karlos", timezone="America/Guayaquil"))
    session.commit()
    monkeypatch.setattr(
        "app.goals.service.utcnow",
        lambda: datetime(2026, 12, 7, 1, 7, tzinfo=UTC),
    )

    goal = WeeklyGoalService(session).progress()

    assert goal.current_week.from_date == date(2026, 11, 30)
    assert goal.current_week.to_date == date(2026, 12, 6)
    assert goal.previous_week.from_date == date(2026, 11, 23)
    assert goal.previous_week.to_date == date(2026, 11, 29)


def test_progress_without_goal_computes_both_weeks(session) -> None:
    add_activity(session, "current-1", date(2026, 12, 1), distance=5000)
    add_activity(session, "current-2", date(2026, 12, 2), distance=10000)
    add_activity(session, "previous-1", date(2026, 11, 25), distance=7000)
    add_activity(
        session, "current-strength", date(2026, 12, 1), distance=5000, sport_type=402
    )

    goal = WeeklyGoalService(session).progress(today=date(2026, 12, 2))

    assert goal.target_distance_meters is None
    assert goal.current_week.from_date == date(2026, 11, 30)
    assert goal.current_week.to_date == date(2026, 12, 6)
    assert goal.current_week.distance_meters == 15000
    assert goal.previous_week.from_date == date(2026, 11, 23)
    assert goal.previous_week.to_date == date(2026, 11, 29)
    assert goal.previous_week.distance_meters == 7000
    assert goal.updated_at is None


def test_set_target_updates_same_week(session) -> None:
    service = WeeklyGoalService(session)
    first = service.set_target(40000, today=date(2026, 12, 2))
    second = service.set_target(45000, today=date(2026, 12, 4))

    assert first.target_distance_meters == 40000
    assert second.target_distance_meters == 45000
    assert second.current_week.distance_meters == 0
    assert session.query(WeeklyRunningGoal).count() == 1
    assert second.updated_at is not None


def test_goal_from_previous_week_remains_active(session) -> None:
    service = WeeklyGoalService(session)
    service.set_target(30000, today=date(2026, 11, 23))

    goal = service.progress(today=date(2026, 12, 2))
    assert goal.target_distance_meters == 30000


def test_set_target_creates_history_in_new_week(session) -> None:
    service = WeeklyGoalService(session)
    service.set_target(40000, today=date(2026, 11, 30))
    service.set_target(50000, today=date(2026, 12, 7))

    assert session.query(WeeklyRunningGoal).count() == 2
    assert service.progress(today=date(2026, 12, 1)).target_distance_meters == 40000
    assert service.progress(today=date(2026, 12, 8)).target_distance_meters == 50000
