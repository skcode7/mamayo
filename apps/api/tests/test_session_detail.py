from __future__ import annotations

from datetime import UTC, date, datetime

import pytest

from app.models import (
    Activity,
    ActivityFitMetrics,
    ActivityExerciseFeedback,
    ScheduledWorkout,
    UserProfile,
)
from app.session_detail.heart_rate import build_heart_rate
from app.session_detail.service import SessionDetailService
from app.session_detail.segments import activity_sport, build_session_segments

LAPS = [
    {
        "message_index": 0,
        "distance_meters": 1378.97,
        "duration_seconds": 600.0,
        "pace_seconds_per_km": 435.1,
        "speed_kmh": 8.27,
        "avg_hr": 130,
        "max_hr": 145,
    },
    {
        "message_index": 1,
        "distance_meters": 7000.0,
        "duration_seconds": 2621.79,
        "pace_seconds_per_km": 374.5,
        "speed_kmh": 9.61,
        "avg_hr": 155,
        "max_hr": 170,
    },
    {
        "message_index": 2,
        "distance_meters": 2715.33,
        "duration_seconds": 961.09,
        "pace_seconds_per_km": 354.0,
        "speed_kmh": 10.17,
        "avg_hr": 160,
        "max_hr": 175,
    },
]

SECTIONS = [
    {"sectionType": 1, "targetType": 2, "targetValue": 600},
    {"sectionType": 2, "targetType": 1, "targetValue": 7000},
    {"sectionType": 2, "targetType": 1, "targetValue": 3000},
    {"sectionType": 4, "targetType": 2, "targetValue": 600},
]

SETS = [
    {
        "set_type": "active",
        "category": "squat",
        "exercise": "squat",
        "duration_seconds": 60.0,
        "repetitions": 8,
        "weight_kg": 20.0,
        "volume_kg": 160.0,
        "rest_after_seconds": 30.0,
        "avg_hr": 100,
        "max_hr": 120,
        "block": "trabajo",
    },
    {
        "set_type": "active",
        "category": "squat",
        "exercise": "squat",
        "duration_seconds": 60.0,
        "repetitions": 8,
        "weight_kg": 20.0,
        "volume_kg": 160.0,
        "rest_after_seconds": 30.0,
        "avg_hr": 104,
        "max_hr": 122,
        "block": "trabajo",
    },
]


def seed_activity(
    session,
    *,
    sport_type: int = 100,
    sport_name: str = "Outdoor Run",
    started_at: datetime | None = None,
) -> Activity:
    row = Activity(
        external_id=f"a-{sport_type}-{sport_name}",
        sport_type=sport_type,
        sport_name=sport_name,
        started_at=started_at or datetime(2026, 12, 5, 15, 0, tzinfo=UTC),
    )
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


def seed_metrics(
    session,
    activity: Activity,
    *,
    laps: list | None = None,
    sets: list | None = None,
    series: dict | None = None,
) -> ActivityFitMetrics:
    row = ActivityFitMetrics(
        activity_id=activity.id,
        status="parsed",
        parser_version=2,
        summary={},
        laps=laps or [],
        sets=sets or [],
        splits=[],
        structure={},
        series=series,
    )
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


def seed_workout(session, *, structure: dict, sport_type: int = 1):
    row = ScheduledWorkout(
        external_key="standalone:7",
        date=date(2026, 12, 5),
        name="Trote suave",
        sport_type=sport_type,
        structure=structure,
    )
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


def test_activity_sport_mapping() -> None:
    assert activity_sport(100) == "running"
    assert activity_sport(101) == "trail"
    assert activity_sport(200) == "cycling"
    assert activity_sport(203) == "cycling"
    assert activity_sport(999, "Gravel Bike") == "cycling"
    assert activity_sport(400) == "gym_cardio"
    assert activity_sport(4) == "strength"


def test_planned_phases_pair_measured_laps(session) -> None:
    activity = seed_activity(session)
    metrics = seed_metrics(session, activity, laps=LAPS)
    workout = seed_workout(session, structure={"sections": SECTIONS})

    source, segments = build_session_segments(activity, metrics, workout)

    assert source == "planned"
    assert [segment.label for segment in segments] == [
        "Calentamiento · 10:00",
        "7,00 km",
        "3,00 km",
        "Enfriamiento · 10:00",
    ]
    assert [segment.key for segment in segments] == [
        "phase:0",
        "phase:1",
        "phase:2",
        "phase:3",
    ]
    assert segments[0].measured["duration_seconds"] == 600.0
    assert segments[1].measured["distance_meters"] == 7000.0
    assert segments[2].measured["distance_meters"] == 2715.33
    assert segments[3].measured is None


def test_running_alias_plan_code_is_used_for_session_detail(session) -> None:
    activity = seed_activity(session)
    seed_metrics(session, activity, laps=LAPS)
    seed_workout(
        session,
        sport_type=100,
        structure={"sections": SECTIONS},
    )

    detail = SessionDetailService(session).get(activity.id)

    assert detail.source == "planned"
    assert len(detail.segments) == len(SECTIONS)


def test_without_plan_uses_measured_laps(session) -> None:
    activity = seed_activity(session)
    metrics = seed_metrics(session, activity, laps=LAPS)

    source, segments = build_session_segments(activity, metrics, None)

    assert source == "fit"
    assert [segment.label for segment in segments] == ["Lap 1", "Lap 2", "Lap 3"]
    assert [segment.key for segment in segments] == ["lap:0", "lap:1", "lap:2"]
    assert segments[0].measured["distance_meters"] == 1378.97


def test_gravel_bike_uses_measured_laps(session) -> None:
    ride = seed_activity(session, sport_type=203, sport_name="Gravel Bike")
    metrics = seed_metrics(session, ride, laps=LAPS)

    source, segments = build_session_segments(ride, metrics, None)

    assert source == "fit"
    assert [segment.label for segment in segments] == ["Lap 1", "Lap 2", "Lap 3"]


def test_strength_uses_work_groups(session) -> None:
    activity = seed_activity(session, sport_type=4, sport_name="Strength")
    metrics = seed_metrics(session, activity, sets=SETS)

    source, segments = build_session_segments(activity, metrics, None)

    assert source == "strength"
    assert [segment.key for segment in segments] == ["squat:squat"]
    assert segments[0].measured["series"] == 2
    assert segments[0].measured["volume_kg"] == 320.0


def test_group_section_is_one_segment(session) -> None:
    activity = seed_activity(session)
    metrics = seed_metrics(session, activity, laps=LAPS)
    workout = seed_workout(
        session,
        structure={
            "sections": [
                {
                    "intervalGroup": True,
                    "repeats": 8,
                    "sets": [{"sectionType": 2, "targetType": 1, "targetValue": 400}],
                }
            ]
        },
    )

    _, segments = build_session_segments(activity, metrics, workout)

    assert segments[0].label == "8 × 400 m"
    assert segments[0].target["repeats"] == 8
    assert segments[0].measured is None
    assert len([segment for segment in segments if segment.kind == "lap"]) == 3


def test_heart_rate_zones_and_buckets(session) -> None:
    buckets = [
        {"at": "2026-11-30T10:22:00+00:00", "samples": 60, "avg": 80.0, "min": 70, "max": 90},
        {"at": "2026-11-30T10:23:00+00:00", "samples": 60, "avg": 100.0, "min": 90, "max": 110},
    ]

    detail = build_heart_rate({"heart_rate_minutes": buckets}, 120)

    assert detail["summary"]["samples"] == 120
    assert detail["summary"]["avg"] == 90.0
    assert detail["summary"]["min"] == 70
    assert detail["summary"]["max"] == 110
    zones = {zone["zone"]: zone for zone in detail["zones"]}
    assert zones[2]["seconds"] == 60
    assert zones[4]["seconds"] == 60

    assert build_heart_rate({"heart_rate_minutes": buckets}, None)["zones"] is None
    assert build_heart_rate(None, 120) is None


def test_session_detail_running_planned_and_feedback(session, client) -> None:
    activity = seed_activity(session)
    seed_metrics(session, activity, laps=LAPS, series={"heart_rate_minutes": []})
    seed_workout(session, structure={"sections": SECTIONS})

    response = client.get(f"/activities/{activity.id}/session-detail")
    assert response.status_code == 200
    body = response.json()
    assert body["source"] == "planned"
    assert body["sport"] == "running"
    assert body["segments"][0]["label"] == "Calentamiento · 10:00"
    assert body["segments"][0]["feedback"] is None

    saved = client.put(
        f"/activities/{activity.id}/exercise-feedback/phase:0",
        json={"content": "Buen calentamiento."},
    )
    assert saved.status_code == 200

    again = client.get(f"/activities/{activity.id}/session-detail")
    assert again.json()["segments"][0]["feedback"] == "Buen calentamiento."


def test_session_detail_without_plan_and_lap_feedback(session, client) -> None:
    activity = seed_activity(session)
    seed_metrics(session, activity, laps=LAPS)

    response = client.get(f"/activities/{activity.id}/session-detail")
    assert response.status_code == 200
    body = response.json()
    assert body["source"] == "fit"
    assert body["segments"][0]["label"] == "Lap 1"

    saved = client.put(
        f"/activities/{activity.id}/exercise-feedback/lap:1",
        json={"content": "Ritmo controlado."},
    )
    assert saved.status_code == 200
    deleted = client.put(
        f"/activities/{activity.id}/exercise-feedback/lap:1", json={"content": "  "}
    )
    assert deleted.status_code == 204


def test_session_detail_strength(session, client) -> None:
    activity = seed_activity(session, sport_type=4, sport_name="Strength")
    seed_metrics(session, activity, sets=SETS)

    body = client.get(f"/activities/{activity.id}/session-detail").json()

    assert body["source"] == "strength"
    assert body["segments"][0]["key"] == "squat:squat"
    assert body["segments"][0]["kind"] == "exercise"


def test_session_detail_gym_cardio(session, client) -> None:
    session.add(UserProfile(nickname="karlos", max_hr=200, timezone="America/Guayaquil"))
    session.commit()
    activity = seed_activity(session, sport_type=400, sport_name="Gym Cardio")
    seed_metrics(
        session,
        activity,
        series={
            "heart_rate_minutes": [
                {"at": "2026-11-30T10:22:00+00:00", "samples": 60, "avg": 80.0, "min": 70, "max": 90},
                {"at": "2026-11-30T10:23:00+00:00", "samples": 60, "avg": 130.0, "min": 120, "max": 140},
            ]
        },
    )

    body = client.get(f"/activities/{activity.id}/session-detail").json()

    assert body["source"] == "none"
    assert body["segments"] == []
    assert body["heart_rate"]["summary"]["samples"] == 120
    assert body["heart_rate"]["zones"] is not None


def test_session_detail_empty_and_not_found(session, client) -> None:
    activity = seed_activity(session, sport_type=400, sport_name="Gym Cardio")

    body = client.get(f"/activities/{activity.id}/session-detail").json()
    assert body["segments"] == []
    assert body["heart_rate"] is None

    assert client.get("/activities/999/session-detail").status_code == 404


@pytest.mark.parametrize("key", ["phase:99", "lap:99", "squat:squat"])
def test_feedback_rejects_unknown_segment(session, client, key) -> None:
    activity = seed_activity(session)
    seed_metrics(session, activity, laps=LAPS)

    response = client.put(
        f"/activities/{activity.id}/exercise-feedback/{key}",
        json={"content": "No existe."},
    )

    assert response.status_code == 404


def test_feedback_length_limit(session, client) -> None:
    activity = seed_activity(session)
    seed_metrics(session, activity, laps=LAPS)

    response = client.put(
        f"/activities/{activity.id}/exercise-feedback/lap:0",
        json={"content": "x" * 2001},
    )

    assert response.status_code == 422
    assert (
        session.query(ActivityExerciseFeedback)
        .filter_by(activity_id=activity.id)
        .count()
        == 0
    )
