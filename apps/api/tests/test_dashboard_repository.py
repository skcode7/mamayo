from __future__ import annotations

from datetime import UTC, date, datetime, time, timedelta

from app.dashboard.repository import DashboardRepository
from app.models import (
    Activity,
    Competition,
    HealthDaily,
    ScheduledWorkout,
    TrainingPlan,
)


def add_activity(
    session,
    external_id: str,
    started: datetime,
    *,
    distance: int | None = None,
    duration: int | None = None,
    avg_hr: int | None = None,
    sport_type: int = 100,
    sport_name: str = "Outdoor Run",
) -> Activity:
    row = Activity(
        external_id=external_id,
        sport_type=sport_type,
        sport_name=sport_name,
        started_at=started,
        duration_seconds=duration,
        distance_meters=distance,
        avg_hr=avg_hr,
    )
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


def at(day: date) -> datetime:
    return datetime.combine(day, time(hour=12), tzinfo=UTC)


def test_activity_aggregates_and_breakdown(session) -> None:
    repo = DashboardRepository(session)
    start, end = date(2026, 11, 1), date(2026, 11, 30)
    add_activity(session, "a1", at(date(2026, 11, 10)), distance=10000, duration=3600, avg_hr=150)
    add_activity(session, "a2", at(date(2026, 11, 20)), distance=5000, duration=1800, avg_hr=140)
    add_activity(
        session,
        "a3",
        at(date(2026, 11, 25)),
        duration=2700,
        sport_type=402,
        sport_name="Strength",
    )
    add_activity(session, "a4", at(date(2026, 10, 31)), distance=8000, duration=3000)

    aggregates = repo.activity_aggregates(start, end)
    assert aggregates.count == 3
    assert aggregates.distance_meters == 15000
    assert aggregates.duration_seconds == 8100
    assert aggregates.avg_hr == 145.0
    assert aggregates.pace_duration_seconds == 5400
    assert aggregates.pace_distance_meters == 15000

    breakdown = repo.activities_by_sport(start, end)
    assert breakdown[0] == (100, "Outdoor Run", 2, 15000, 5400)
    assert breakdown[1] == (402, "Strength", 1, 0, 2700)


def test_recent_activities_limits_and_orders(session) -> None:
    repo = DashboardRepository(session)
    for index in range(6):
        add_activity(
            session,
            f"recent-{index}",
            at(date(2026, 11, 10) + timedelta(days=index)),
            distance=5000,
            duration=1800,
        )

    rows = repo.recent_activities(limit=5)
    assert len(rows) == 5
    assert rows[0].external_id == "recent-5"
    assert rows[-1].external_id == "recent-1"


def test_health_latest_and_averages_ignore_nulls(session) -> None:
    repo = DashboardRepository(session)
    start, end = date(2026, 11, 1), date(2026, 11, 30)
    session.add_all(
        [
            HealthDaily(
                date=date(2026, 11, 1),
                hrv_avg_ms=40,
                resting_hr=50,
                sleep_total_minutes=420,
                recovery_pct=70,
                stress_avg=20,
            ),
            HealthDaily(
                date=date(2026, 11, 2),
                hrv_avg_ms=50,
                sleep_total_minutes=480,
                recovery_pct=80,
            ),
            HealthDaily(
                date=date(2026, 11, 3),
                resting_hr=52,
                stress_avg=30,
            ),
            HealthDaily(
                date=date(2026, 10, 31),
                hrv_avg_ms=99,
                resting_hr=99,
            ),
        ]
    )
    session.commit()

    latest = repo.latest_health(start, end)
    assert latest is not None
    assert latest.date == date(2026, 11, 3)

    averages = repo.health_averages(start, end)
    assert averages.hrv_avg_ms == 45.0
    assert averages.resting_hr == 51.0
    assert averages.sleep_total_minutes == 450.0
    assert averages.recovery_pct == 75.0
    assert averages.stress_avg == 25.0


def test_active_plan_prefers_latest_in_progress(session) -> None:
    repo = DashboardRepository(session)
    session.add_all(
        [
            TrainingPlan(
                external_id="p1",
                name="Plan viejo",
                status="In progress",
                start_date=date(2026, 10, 1),
            ),
            TrainingPlan(
                external_id="p2",
                name="Plan nuevo",
                status="In progress",
                start_date=date(2026, 11, 20),
            ),
            TrainingPlan(
                external_id="p3",
                name="Plan futuro",
                status="Not started",
                start_date=date(2026, 12, 1),
            ),
        ]
    )
    session.commit()

    plan = repo.active_plan()
    assert plan is not None
    assert plan.external_id == "p2"


def test_upcoming_workouts_skip_completed(session) -> None:
    repo = DashboardRepository(session)
    today = date(2026, 11, 30)
    session.add_all(
        [
            ScheduledWorkout(
                external_key="done",
                date=today,
                name="Sesion hecha",
                status="Completed",
            ),
            ScheduledWorkout(
                external_key="today",
                date=today,
                name="Sesion pendiente",
                status="Not started",
            ),
            ScheduledWorkout(
                external_key="next",
                date=today + timedelta(days=2),
                name="Sesion futura",
                status="Not started",
            ),
        ]
    )
    session.commit()

    upcoming = repo.upcoming_workouts(today)

    assert [row.name for row in upcoming] == [
        "Sesion pendiente",
        "Sesion futura",
    ]


def test_upcoming_workouts_and_recent_competitions(session) -> None:
    repo = DashboardRepository(session)
    today = date(2026, 11, 30)
    for offset in [-1, 0, 1, 2, 3, 4, 5]:
        session.add(
            ScheduledWorkout(
                external_key=f"w{offset}",
                date=today + timedelta(days=offset),
                name=f"Sesion {offset}",
            )
        )
    for index in range(4):
        session.add(
            Competition(
                date=date(2026, 11, 1) + timedelta(days=index * 10),
                name=f"Carrera {index}",
                normalized_name=f"carrera {index}",
                distance_meters=10000,
            )
        )
    session.commit()

    upcoming = repo.upcoming_workouts(today)
    assert len(upcoming) == 5
    assert upcoming[0].date == today
    assert upcoming[-1].date == today + timedelta(days=4)

    competitions = repo.recent_competitions()
    assert len(competitions) == 3
    assert competitions[0].name == "Carrera 3"
    assert competitions[-1].name == "Carrera 1"
