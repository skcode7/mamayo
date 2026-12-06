from __future__ import annotations

from datetime import UTC, datetime, time, timedelta

from app.analysis.context import build_analysis_context
from app.goals.service import week_start
from app.models import Activity, ActivityNote, ScheduledWorkout, WeeklyRunningGoal
from app.time import utcnow


def make_activity(
    external_id: str,
    sport_type: int,
    sport_name: str,
    started_at: datetime,
    *,
    distance_meters: int | None = None,
    deleted: bool = False,
) -> Activity:
    return Activity(
        external_id=external_id,
        sport_type=sport_type,
        sport_name=sport_name,
        location=sport_name,
        started_at=started_at,
        ended_at=started_at + timedelta(minutes=30),
        duration_seconds=1800,
        distance_meters=distance_meters,
        avg_hr=140,
        calories=200,
        deleted_at=started_at if deleted else None,
    )


def test_context_separates_history_and_current_week(session) -> None:
    activity_day = datetime(2026, 11, 26, 14, 0, tzinfo=UTC)
    analyzed = make_activity(
        "run-3", 100, "Outdoor Run", activity_day, distance_meters=5700
    )
    strength_history = make_activity(
        "strength-1",
        402,
        "Strength",
        datetime(2026, 11, 24, 10, 0, tzinfo=UTC),
    )
    session.add(analyzed)
    session.add_all(
        [
            make_activity(
                "run-1",
                100,
                "Outdoor Run",
                datetime(2026, 11, 20, 10, 0, tzinfo=UTC),
                distance_meters=5000,
            ),
            strength_history,
            make_activity(
                "run-2",
                100,
                "Outdoor Run",
                datetime(2026, 11, 29, 10, 0, tzinfo=UTC),
                distance_meters=13500,
            ),
            make_activity(
                "strength-2",
                402,
                "Strength",
                datetime(2026, 12, 1, 10, 0, tzinfo=UTC),
            ),
            make_activity(
                "deleted",
                100,
                "Outdoor Run",
                datetime(2026, 11, 23, 10, 0, tzinfo=UTC),
                distance_meters=9000,
                deleted=True,
            ),
        ]
    )
    session.flush()
    quality_note = ActivityNote(
        activity_id=strength_history.id,
        content="Remate con 4x20\nBuena sesión.",
    )
    session.add(quality_note)
    session.add_all(
        [
            WeeklyRunningGoal(
                effective_from=week_start(activity_day.date()),
                target_distance_meters=15000,
            ),
            WeeklyRunningGoal(
                effective_from=week_start(utcnow().date()),
                target_distance_meters=15000,
            ),
            ScheduledWorkout(
                external_key="plan:p:1",
                date=datetime(2026, 11, 27).date(),
                name="P10574",
                sport_type=4,
                status="Completed",
                estimated_seconds=2884,
            ),
            ScheduledWorkout(
                external_key="plan:p:done",
                date=utcnow().date(),
                name="P-done",
                sport_type=4,
                status="Completed",
                estimated_seconds=1800,
            ),
            ScheduledWorkout(
                external_key="plan:p:2",
                date=utcnow().date() + timedelta(days=1),
                name="P11873",
                sport_type=4,
                status="Not started",
                estimated_seconds=2802,
            ),
        ]
    )
    session.commit()

    context = build_analysis_context(session, analyzed)

    historical = context["historical"]
    current = context["current"]
    assert historical["week_start"] == "2026-11-23"
    assert historical["goal"]["target_meters"] == 15000
    assert historical["goal"]["current_km"] == 5.7
    assert historical["goal"]["as_of"] == "2026-11-26"
    assert historical["history"]["runs"] == 1
    assert historical["history"]["run_km"] == 5.0
    assert historical["history"]["strength"] == 1
    assert historical["history"]["last_quality"]["date"] == "2026-11-24"
    assert historical["next_workout"]["name"] == "P10574"
    assert historical["next_workout"]["sport"] == "Fuerza"
    assert historical["next_workout"]["is_code"] is True

    assert current["goal"]["target_meters"] == 15000
    assert current["next_workout"]["name"] == "P11873"
    assert current["next_workout"]["date"] == (
        utcnow().date() + timedelta(days=1)
    ).isoformat()


def test_context_handles_missing_goal_history_and_plan(session) -> None:
    activity = make_activity(
        "run-1",
        100,
        "Outdoor Run",
        datetime(2026, 11, 20, 10, 0, tzinfo=UTC),
        distance_meters=5000,
    )
    session.add(activity)
    session.commit()

    context = build_analysis_context(session, activity)

    assert context["historical"]["goal"]["target_meters"] is None
    assert context["historical"]["history"]["runs"] == 0
    assert context["historical"]["next_workout"] is None
    assert context["current"]["next_workout"] is None


def test_context_counts_gravel_bike_as_cycling(session, monkeypatch) -> None:
    monkeypatch.setattr(
        "app.analysis.context.utcnow",
        lambda: datetime(2026, 12, 6, 15, 0, tzinfo=UTC),
    )
    ride = make_activity(
        "gravel-1",
        203,
        "Gravel Bike",
        datetime(2026, 12, 5, 15, 0, tzinfo=UTC),
        distance_meters=7790,
    )
    session.add(ride)
    session.commit()

    context = build_analysis_context(session, ride)

    assert context["current"]["history"]["cycling"] == 1
    assert context["current"]["history"]["runs"] == 0
