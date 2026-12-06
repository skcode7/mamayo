from __future__ import annotations

from datetime import UTC, date, datetime

from app.models import (
    Activity,
    ActivityNote,
    BodyMeasurement,
    FitnessSnapshot,
    ScheduledWorkout,
    UserProfile,
)
from app.workout_context.context import build_workout_context

TODAY = date(2026, 12, 5)


def activity(
    session,
    *,
    external_id: str,
    day: int,
    sport_type: int = 100,
    sport_name: str = "Running",
    distance_meters: int | None = 10000,
    parsed: dict | None = None,
) -> Activity:
    row = Activity(
        external_id=external_id,
        sport_type=sport_type,
        sport_name=sport_name,
        started_at=datetime(2026, 12, day, 15, 0, tzinfo=UTC),
        duration_seconds=3000,
        distance_meters=distance_meters,
        coros_detail={"parsed": parsed} if parsed is not None else None,
    )
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


def scheduled(
    session,
    *,
    day: date,
    name: str,
    sport_type: int | None,
    structure: dict | None = None,
) -> ScheduledWorkout:
    row = ScheduledWorkout(
        external_key=f"plan:test:{day.isoformat()}:{name}",
        date=day,
        name=name,
        sport_type=sport_type,
        estimated_seconds=2700,
        structure=structure,
    )
    session.add(row)
    session.commit()
    return row


def test_full_load_window_sums_measured_values(session) -> None:
    activity(
        session,
        external_id="run-1",
        day=5,
        parsed={
            "training_load": 120,
            "aerobic_te": 3.5,
            "anaerobic_te": 1.0,
            "perceived_effort": "Somewhat Tired",
        },
    )
    activity(
        session,
        external_id="run-2",
        day=4,
        distance_meters=5000,
        parsed={
            "training_load": 80,
            "aerobic_te": 2.5,
            "anaerobic_te": 0.5,
            "perceived_effort": "Easy",
        },
    )
    activity(
        session,
        external_id="bike-1",
        day=3,
        sport_type=200,
        sport_name="Cycling",
        distance_meters=None,
        parsed={"training_load": 60, "perceived_effort": "Easy"},
    )

    window = build_workout_context(session, today=TODAY)["windows"]["last_7_days"]

    assert window["activities"] == 3
    assert window["sessions_by_sport"] == {"running": 2, "cycling": 1}
    assert window["running_km"] == 15.0
    assert window["training_load"] == {"total": 260.0, "with_data": 3}
    assert window["aerobic_te_avg"] == 3.0
    assert window["anaerobic_te_avg"] == 0.8
    assert window["perceived_effort"] == {"Somewhat Tired": 1, "Easy": 2}
    assert window["consecutive_days"] == 3
    assert window["missing"] == {
        "training_load": 0,
        "aerobic_te": 1,
        "anaerobic_te": 1,
        "perceived_effort": 0,
        "running_distance": 0,
    }


def test_partial_load_sums_only_values_with_data(session) -> None:
    activity(session, external_id="run-1", day=5, parsed={"training_load": 100})
    activity(session, external_id="run-2", day=4, parsed={})

    window = build_workout_context(session, today=TODAY)["windows"]["last_7_days"]

    assert window["activities"] == 2
    assert window["training_load"] == {"total": 100.0, "with_data": 1}
    assert window["aerobic_te_avg"] is None
    assert window["missing"]["training_load"] == 1
    assert window["missing"]["aerobic_te"] == 2
    assert window["missing"]["perceived_effort"] == 2


def test_no_activities_reports_zero_totals_without_inventing_load(session) -> None:
    context = build_workout_context(session, today=TODAY)

    for key in ("last_7_days", "last_14_days"):
        window = context["windows"][key]
        assert window["activities"] == 0
        assert window["sessions_by_sport"] == {}
        assert window["running_km"] == 0.0
        assert window["training_load"] == {"total": 0.0, "with_data": 0}
        assert window["aerobic_te_avg"] is None
        assert window["consecutive_days"] == 0
        assert all(value == 0 for value in window["missing"].values())


def test_gravel_bike_counts_as_cycling(session) -> None:
    activity(
        session,
        external_id="gravel-1",
        day=5,
        sport_type=203,
        sport_name="Gravel Bike",
        distance_meters=7790,
    )

    window = build_workout_context(session, today=TODAY)["windows"]["last_7_days"]

    assert window["sessions_by_sport"] == {"cycling": 1}
    assert window["running_km"] == 0.0


def test_strength_without_detail_is_counted_not_estimated(session) -> None:
    activity(
        session,
        external_id="strength-1",
        day=5,
        sport_type=4,
        sport_name="Strength",
        distance_meters=None,
    )

    window = build_workout_context(session, today=TODAY)["windows"]["last_7_days"]

    assert window["sessions_by_sport"] == {"strength": 1}
    assert window["running_km"] == 0.0
    assert window["training_load"] == {"total": 0.0, "with_data": 0}
    assert window["missing"]["training_load"] == 1
    assert window["missing"]["running_distance"] == 0


def test_running_session_keeps_structure_and_empty_days_are_free(session) -> None:
    structure = {
        "dayNo": 1,
        "courseName": "P10573",
        "sportType": 100,
        "phases": [
            {"type": "warmup", "durationSeconds": 600},
            {"type": "work", "distanceMeters": 8000},
        ],
    }
    scheduled(session, day=date(2026, 12, 6), name="P10573", sport_type=100, structure=structure)
    scheduled(
        session,
        day=date(2026, 12, 8),
        name="P10580",
        sport_type=4,
        structure={"dayNo": 3, "courseName": "P10580", "sportType": 4},
    )

    upcoming = build_workout_context(session, today=TODAY)["upcoming"]

    assert upcoming["from"] == "2026-12-05"
    assert upcoming["to"] == "2026-12-11"
    assert len(upcoming["days"]) == 7
    assert upcoming["free_dates"] == [
        "2026-12-05",
        "2026-12-07",
        "2026-12-09",
        "2026-12-10",
        "2026-12-11",
    ]

    running = upcoming["days"][1]["sessions"][0]
    assert running["sport"] == "running"
    assert running["detail"] == "structure"
    assert running["detail_note"] is None
    assert running["structure"] == structure

    strength = upcoming["days"][3]["sessions"][0]
    assert strength["sport"] == "strength"
    assert strength["detail"] == "sport_only"
    assert "ejercicios" in strength["detail_note"]
    assert strength["structure"] == {"dayNo": 3, "courseName": "P10580", "sportType": 4}


def test_session_without_structure_is_marked_missing(session) -> None:
    scheduled(session, day=date(2026, 12, 7), name="Standalone", sport_type=100)

    session_item = build_workout_context(session, today=TODAY)["upcoming"]["days"][2][
        "sessions"
    ][0]

    assert session_item["detail"] == "missing"
    assert session_item["structure"] is None
    assert session_item["detail_note"]


def test_profile_reports_missing_values_without_defaults(session) -> None:
    session.add(UserProfile(nickname="karlos", max_hr=190, hr_zones=None))
    session.commit()

    profile = build_workout_context(session, today=TODAY)["profile"]

    assert profile["max_hr"] == 190
    assert profile["hr_zones"] is None
    assert profile["weight_kg"] is None
    assert profile["threshold_pace_seconds_per_km"] is None
    assert profile["training_preferences"] is None
    assert profile["missing"] == [
        "hr_zones",
        "weight_kg",
        "threshold_pace_seconds_per_km",
        "training_preferences",
    ]


def test_profile_complete_values_are_included(session) -> None:
    session.add(
        UserProfile(
            nickname="karlos",
            max_hr=190,
            hr_zones=[{"zone": 1, "min_bpm": 95, "max_bpm": 114, "label": "Recuperación"}],
            training_preferences={"available_weekdays": [0, 2], "max_session_minutes": 60},
        )
    )
    session.add(BodyMeasurement(measured_on=TODAY, weight_kg=74.5))
    session.add(
        FitnessSnapshot(
            captured_on=TODAY,
            threshold_pace_seconds_per_km=312,
            source="coros",
        )
    )
    session.commit()

    profile = build_workout_context(session, today=TODAY)["profile"]

    assert profile["weight_kg"] == 74.5
    assert profile["threshold_pace_seconds_per_km"] == 312
    assert profile["hr_zones"][0]["label"] == "Recuperación"
    assert profile["training_preferences"]["max_session_minutes"] == 60
    assert profile["missing"] == []


def test_activity_section_includes_detail_and_notes(session) -> None:
    row = activity(
        session,
        external_id="run-9",
        day=5,
        parsed={"training_load": 90, "perceived_effort": "Somewhat Tired"},
    )
    session.add(ActivityNote(activity_id=row.id, kind="feedback", content="Pesadas las piernas."))
    session.commit()

    section = build_workout_context(session, today=TODAY, activity=row)["activity"]

    assert section["id"] == row.id
    assert section["date"] == "2026-12-05"
    assert section["sport"] == "running"
    assert section["training_load"] == 90.0
    assert section["aerobic_te"] is None
    assert section["perceived_effort"] == "Somewhat Tired"
    assert section["notes"] == [{"kind": "feedback", "content": "Pesadas las piernas."}]
