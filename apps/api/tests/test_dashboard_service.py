from __future__ import annotations

from datetime import UTC, date, datetime, time, timedelta

from app.dashboard.service import DashboardService
from app.models import (
    Activity,
    Competition,
    HealthDaily,
    ScheduledWorkout,
    TrainingPlan,
    UserProfile,
)


def at(day: date) -> datetime:
    return datetime.combine(day, time(hour=12), tzinfo=UTC)


def test_empty_summary_is_deterministic(session) -> None:
    today = date(2026, 11, 30)
    summary = DashboardService(session).summary(days=7, today=today)

    assert summary.period.days == 7
    assert summary.period.from_date == date(2026, 11, 24)
    assert summary.period.to_date == today
    assert summary.activities.count == 0
    assert summary.activities.distance_meters == 0
    assert summary.activities.duration_seconds == 0
    assert summary.activities.avg_pace_seconds_per_km is None
    assert summary.activities.avg_hr is None
    assert summary.activities.by_sport == []
    assert summary.activities.recent == []
    assert summary.health.latest is None
    assert summary.health.averages.hrv_avg_ms is None
    assert summary.health.averages.resting_hr is None
    assert summary.health.averages.sleep_total_minutes is None
    assert summary.health.averages.recovery_pct is None
    assert summary.health.averages.stress_avg is None
    assert summary.training.active_plan is None
    assert summary.training.upcoming == []
    assert summary.competitions.recent == []
    assert summary.generated_at is not None


def test_summary_uses_profile_local_date_after_midnight_utc(
    session, monkeypatch
) -> None:
    session.add(UserProfile(nickname="karlos", timezone="America/Guayaquil"))
    session.commit()
    monkeypatch.setattr(
        "app.goals.service.utcnow",
        lambda: datetime(2026, 12, 7, 1, 7, tzinfo=UTC),
    )

    summary = DashboardService(session).summary(days=10)

    assert summary.period.to_date == date(2026, 12, 6)
    assert summary.period.from_date == date(2026, 11, 27)
    assert summary.weekly_goal.current_week.from_date == date(2026, 11, 30)
    assert summary.weekly_goal.current_week.to_date == date(2026, 12, 6)


def test_summary_aggregates_period_and_recent_data(session) -> None:
    today = date(2026, 11, 30)
    session.add_all(
        [
            Activity(
                external_id="inside",
                sport_type=100,
                sport_name="Outdoor Run",
                started_at=at(date(2026, 11, 25)),
                distance_meters=10000,
                duration_seconds=3600,
                avg_hr=150,
            ),
            Activity(
                external_id="outside",
                sport_type=100,
                sport_name="Outdoor Run",
                started_at=at(date(2026, 11, 1)),
                distance_meters=8000,
                duration_seconds=3000,
                avg_hr=140,
            ),
            HealthDaily(
                date=date(2026, 11, 28),
                hrv_avg_ms=50,
                resting_hr=50,
                sleep_total_minutes=420,
                recovery_pct=70,
                stress_avg=20,
            ),
            HealthDaily(
                date=date(2026, 11, 29),
                hrv_avg_ms=60,
                sleep_total_minutes=480,
            ),
            TrainingPlan(
                external_id="plan-1",
                name="Plan activo",
                status="In progress",
                start_date=date(2026, 11, 20),
                end_date=date(2026, 12, 20),
                weeks=4,
            ),
            ScheduledWorkout(
                external_key="past",
                date=date(2026, 11, 20),
                name="Sesion pasada",
            ),
            ScheduledWorkout(
                external_key="today",
                date=today,
                name="Sesion de hoy",
                sport_type=4,
            ),
            ScheduledWorkout(
                external_key="next",
                date=today + timedelta(days=2),
                name="Sesion siguiente",
                sport_type=4,
            ),
            Competition(
                date=date(2026, 11, 1),
                name="Carrera vieja",
                normalized_name="carrera vieja",
                discipline="running",
                distance_meters=10000,
                official_time_seconds=3600,
            ),
        ]
    )
    session.commit()

    summary = DashboardService(session).summary(days=7, today=today)

    assert summary.activities.count == 1
    assert summary.activities.distance_meters == 10000
    assert summary.activities.duration_seconds == 3600
    assert summary.activities.avg_pace_seconds_per_km == 360
    assert summary.activities.avg_hr == 150
    assert summary.activities.by_sport[0].sport_type == 100
    assert summary.activities.by_sport[0].count == 1
    assert [row.started_at.date() for row in summary.activities.recent] == [
        date(2026, 11, 25),
        date(2026, 11, 1),
    ]

    assert summary.health.latest is not None
    assert summary.health.latest.date == date(2026, 11, 29)
    assert summary.health.averages.hrv_avg_ms == 55
    assert summary.health.averages.resting_hr == 50
    assert summary.health.averages.sleep_total_minutes == 450
    assert summary.health.averages.recovery_pct == 70
    assert summary.health.averages.stress_avg == 20

    assert summary.training.active_plan is not None
    assert summary.training.active_plan.name == "Plan activo"
    assert [row.name for row in summary.training.upcoming] == [
        "Sesion de hoy",
        "Sesion siguiente",
    ]

    assert len(summary.competitions.recent) == 1
    assert summary.competitions.recent[0].name == "Carrera vieja"
