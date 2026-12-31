from __future__ import annotations

from datetime import UTC, date, datetime
from types import SimpleNamespace

from app.models import Activity, ActivityFitMetrics, ScheduledWorkout, UserProfile
from app.plans.deps import get_plan_sync_service
from app.plans.repository import PlanRepository, ScheduleRepository
from app.plans.base import PlanRecord, ScheduleRecord
from app.sports.sync import SyncError


class FakeService:
    def __init__(self, run=None, error: SyncError | None = None) -> None:
        self.run = run
        self.error = error

    async def sync_plans(self, *, start_date, end_date):
        if self.error:
            raise self.error
        return self.run


def sample_run() -> SimpleNamespace:
    now = datetime(2026, 11, 29, 12, 0, tzinfo=UTC)
    return SimpleNamespace(
        id=1,
        scope="plans",
        status="completed",
        days=28,
        found=2,
        created=2,
        updated=0,
        skipped=0,
        files_downloaded=0,
        files_skipped=0,
        files_failed=0,
        warnings=[],
        error=None,
        started_at=now,
        finished_at=now,
    )


def seed(session) -> None:
    PlanRepository(session).upsert(
        PlanRecord(
            external_id="plan-1",
            name="P10017",
            status="In progress",
            plan_type="custom",
            record_role="execution",
            editable=False,
            overview="P10085",
            start_date=date(2026, 11, 23),
            end_date=date(2027, 1, 22),
            weeks=8,
            frequency=3.0,
        ),
        raw_payload_id=None,
    )
    ScheduleRepository(session).upsert(
        ScheduleRecord(
            date=date(2026, 11, 23),
            name="P10573",
            plan_external_id="plan-1",
            id_in_plan=1,
            estimated_seconds=2694,
        ),
        raw_payload_id=None,
    )


def test_sync_plans_endpoint(app, client) -> None:
    app.dependency_overrides[get_plan_sync_service] = lambda: FakeService(sample_run())
    try:
        response = client.post("/integrations/coros/sync/plans")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["scope"] == "plans"


def test_sync_plans_rejects_invalid_range(client) -> None:
    response = client.post(
        "/integrations/coros/sync/plans?from=2026-12-20&to=2026-12-01"
    )
    assert response.status_code == 422


def test_sync_plans_maps_not_connected(app, client) -> None:
    app.dependency_overrides[get_plan_sync_service] = lambda: FakeService(
        error=SyncError(
            "COROS no está conectado. Vuelve a conectar la integración.",
            status_code=409,
            code="coros_not_connected",
        )
    )
    try:
        response = client.post("/integrations/coros/sync/plans")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 409
    assert response.headers["X-Error-Code"] == "coros_not_connected"
    assert "Vuelve a conectar" in response.json()["detail"]


def test_list_plans(session, client) -> None:
    seed(session)
    response = client.get("/training-plans?limit=10")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["external_id"] == "plan-1"


def test_list_schedule(session, client) -> None:
    seed(session)
    response = client.get("/training-schedule?from=2026-11-23&to=2026-11-30")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["name"] == "P10573"
    assert body["items"][0]["structure"] is None
    assert body["items"][0]["comparison"]["status"] == "pending"
    assert body["items"][0]["comparison"]["activity"] is None
    assert "raw_payload" not in str(body)


def test_list_schedule_compares_available_metrics_and_phases(session, client) -> None:
    seed(session)
    session.add(UserProfile(nickname="karlos", timezone="America/Guayaquil"))
    workout = ScheduleRepository(session).list(limit=10, offset=0)[0][0]
    workout.sport_type = 1
    workout.structure = {
        "sportType": 1,
        "sections": [
            {"sectionType": 2, "targetType": 1, "targetValue": 8000}
        ],
    }
    session.commit()
    activity = Activity(
        external_id="activity-run-1",
        sport_type=100,
        sport_name="Outdoor Run",
        started_at=datetime(2026, 11, 23, 15, 0, tzinfo=UTC),
        duration_seconds=1800,
        distance_meters=8000,
        avg_pace_seconds_per_km=225,
        avg_hr=150,
        calories=400,
    )
    session.add(activity)
    session.flush()
    session.add(
        ActivityFitMetrics(
            activity_id=activity.id,
            status="parsed",
            parser_version=1,
            summary={},
            laps=[
                {
                    "message_index": 0,
                    "distance_meters": 8000,
                    "duration_seconds": 1800,
                    "pace_seconds_per_km": 225,
                    "avg_hr": 150,
                }
            ],
            sets=[],
            splits=[],
            structure={},
        )
    )
    session.commit()

    response = client.get("/training-schedule?from=2026-11-23&to=2026-11-30")

    assert response.status_code == 200
    comparison = response.json()["items"][0]["comparison"]
    assert comparison["status"] == "matched"
    assert comparison["association_source"] == "automatic"
    assert comparison["activity"]["id"] == activity.id
    assert comparison["activity"]["calories"] == 400
    assert comparison["duration_seconds"] == {
        "planned": 2694,
        "actual": 1800,
        "difference": -894,
    }
    assert comparison["distance_meters"] == {
        "planned": 8000,
        "actual": 8000,
        "difference": 0,
    }
    assert len(comparison["phases"]) == 1
    assert comparison["phases"][0]["measured"]["distance_meters"] == 8000
    assert "raw" not in str(response.json())


def test_list_schedule_returns_partial_comparison_for_strength(session, client) -> None:
    seed(session)
    workout = ScheduleRepository(session).list(limit=10, offset=0)[0][0]
    workout.sport_type = 4
    workout.estimated_seconds = None
    workout.structure = {"sportType": 4}
    activity = Activity(
        external_id="activity-strength-1",
        sport_type=402,
        sport_name="Strength",
        started_at=datetime(2026, 11, 23, 15, 0, tzinfo=UTC),
        duration_seconds=1200,
    )
    session.add(activity)
    session.commit()

    response = client.get("/training-schedule?from=2026-11-23&to=2026-11-30")

    assert response.status_code == 200
    comparison = response.json()["items"][0]["comparison"]
    assert comparison["status"] == "matched"
    assert comparison["activity"]["sport_type"] == 402
    assert comparison["duration_seconds"] == {
        "planned": None,
        "actual": 1200,
        "difference": None,
    }
    assert comparison["distance_meters"] is None
    assert comparison["phases"] == []


def test_link_schedule_activity_allows_another_date(session, client) -> None:
    seed(session)
    workout = ScheduleRepository(session).list(limit=10, offset=0)[0][0]
    workout.sport_type = 1
    activity = Activity(
        external_id="activity-run-manual",
        sport_type=100,
        sport_name="Outdoor Run",
        started_at=datetime(2026, 12, 1, 15, 0, tzinfo=UTC),
        duration_seconds=1800,
    )
    session.add(activity)
    session.commit()

    response = client.put(
        f"/training-schedule/{workout.id}/activity",
        json={"activity_id": activity.id},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["comparison"]["status"] == "matched"
    assert body["comparison"]["association_source"] == "manual"
    assert body["comparison"]["activity"]["id"] == activity.id


def test_link_schedule_activity_accepts_running_alias(session, client) -> None:
    seed(session)
    workout = ScheduleRepository(session).list(limit=10, offset=0)[0][0]
    workout.sport_type = 100
    workout.structure = {"sportType": 100, "sections": []}
    activity = Activity(
        external_id="activity-run-alias",
        sport_type=100,
        sport_name="Outdoor Run",
        started_at=datetime(2026, 11, 23, 15, 0, tzinfo=UTC),
        duration_seconds=1800,
    )
    session.add(activity)
    session.commit()

    response = client.put(
        f"/training-schedule/{workout.id}/activity",
        json={"activity_id": activity.id},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["sport_type"] == 1
    assert body["structure"]["sportType"] == 100
    assert body["comparison"]["association_source"] == "manual"
    assert body["comparison"]["activity"]["sport_type"] == 100


def test_list_schedule_matches_running_alias_automatically(session, client) -> None:
    seed(session)
    workout = ScheduleRepository(session).list(limit=10, offset=0)[0][0]
    workout.sport_type = 100
    activity = Activity(
        external_id="activity-run-alias-auto",
        sport_type=100,
        sport_name="Outdoor Run",
        started_at=datetime(2026, 11, 23, 15, 0, tzinfo=UTC),
        duration_seconds=1800,
    )
    session.add(activity)
    session.commit()

    response = client.get("/training-schedule?from=2026-11-23&to=2026-11-30")

    assert response.status_code == 200
    item = response.json()["items"][0]
    assert item["sport_type"] == 1
    assert item["comparison"]["association_source"] == "automatic"
    assert item["comparison"]["activity"]["sport_type"] == 100


def test_manual_link_overrides_automatic_match(session, client) -> None:
    seed(session)
    original = ScheduleRepository(session).list(limit=10, offset=0)[0][0]
    original.sport_type = 1
    replacement = ScheduledWorkout(
        external_key="standalone:replacement",
        date=date(2026, 11, 24),
        name="P10580",
        sport_type=1,
    )
    activity = Activity(
        external_id="activity-run-overridden",
        sport_type=100,
        sport_name="Outdoor Run",
        started_at=datetime(2026, 11, 23, 15, 0, tzinfo=UTC),
    )
    session.add_all([replacement, activity])
    session.commit()

    automatic = client.get("/training-schedule?from=2026-11-23&to=2026-11-24")
    linked = client.put(
        f"/training-schedule/{replacement.id}/activity",
        json={"activity_id": activity.id},
    )
    after = client.get("/training-schedule?from=2026-11-23&to=2026-11-24")

    assert automatic.json()["items"][0]["comparison"]["association_source"] == "automatic"
    assert linked.status_code == 200
    assert linked.json()["comparison"]["association_source"] == "manual"
    rows_by_id = {row["id"]: row for row in after.json()["items"]}
    assert rows_by_id[replacement.id]["comparison"]["activity"]["id"] == activity.id
    assert rows_by_id[original.id]["comparison"]["status"] == "pending"


def test_link_schedule_activity_rejects_conflict_without_replacing_link(
    session, client
) -> None:
    seed(session)
    first = ScheduleRepository(session).list(limit=10, offset=0)[0][0]
    first.sport_type = 1
    second = ScheduledWorkout(
        external_key="standalone:second",
        date=date(2026, 11, 24),
        name="P10580",
        sport_type=1,
    )
    activity = Activity(
        external_id="activity-run-conflict",
        sport_type=100,
        sport_name="Outdoor Run",
        started_at=datetime(2026, 11, 23, 15, 0, tzinfo=UTC),
    )
    session.add_all([second, activity])
    session.commit()

    first_link = client.put(
        f"/training-schedule/{first.id}/activity",
        json={"activity_id": activity.id},
    )
    second_link = client.put(
        f"/training-schedule/{second.id}/activity",
        json={"activity_id": activity.id},
    )
    first_after = client.get("/training-schedule?from=2026-11-23&to=2026-11-24")

    assert first_link.status_code == 200
    assert second_link.status_code == 409
    assert first_after.json()["items"][0]["comparison"]["activity"]["id"] == activity.id


def test_link_schedule_activity_validates_activity_and_sport(session, client) -> None:
    seed(session)
    workout = ScheduleRepository(session).list(limit=10, offset=0)[0][0]
    workout.sport_type = 1
    incompatible = Activity(
        external_id="activity-strength",
        sport_type=402,
        sport_name="Strength",
    )
    session.add(incompatible)
    session.commit()

    missing = client.put(
        f"/training-schedule/{workout.id}/activity",
        json={"activity_id": 9999},
    )
    wrong_sport = client.put(
        f"/training-schedule/{workout.id}/activity",
        json={"activity_id": incompatible.id},
    )
    missing_schedule = client.put(
        "/training-schedule/9999/activity",
        json={"activity_id": incompatible.id},
    )

    assert missing.status_code == 404
    assert wrong_sport.status_code == 422
    assert missing_schedule.status_code == 404


def test_unlink_schedule_activity_suppresses_automatic_match(session, client) -> None:
    seed(session)
    workout = ScheduleRepository(session).list(limit=10, offset=0)[0][0]
    workout.sport_type = 1
    activity = Activity(
        external_id="activity-run-auto",
        sport_type=100,
        sport_name="Outdoor Run",
        started_at=datetime(2026, 11, 23, 15, 0, tzinfo=UTC),
    )
    session.add(activity)
    session.commit()

    linked = client.get("/training-schedule?from=2026-11-23&to=2026-11-30")
    unlinked = client.delete(f"/training-schedule/{workout.id}/activity")
    after = client.get("/training-schedule?from=2026-11-23&to=2026-11-30")

    assert linked.json()["items"][0]["comparison"]["association_source"] == "automatic"
    assert unlinked.status_code == 200
    assert unlinked.json()["comparison"]["association_source"] == "ignored"
    assert after.json()["items"][0]["comparison"]["status"] == "pending"
