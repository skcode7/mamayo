from __future__ import annotations

from datetime import UTC, datetime, timedelta

from app.sports.base import ActivityRecord
from app.sports.repository import ActivityRepository, ActivityFileRepository, RawPayloadRepository


def record(external_id: str = "a-1", distance: int = 5000) -> ActivityRecord:
    start = datetime(2026, 11, 29, 12, 0, tzinfo=UTC)
    return ActivityRecord(
        external_id=external_id,
        sport_type=100,
        sport_name="Outdoor Run",
        location="Test",
        started_at=start,
        ended_at=start + timedelta(minutes=30),
        duration_seconds=1800,
        distance_meters=distance,
        avg_pace_seconds_per_km=360,
        avg_hr=140,
        calories=300,
        sets=None,
    )


def seed(session, *, distance: int = 5000):
    raw = RawPayloadRepository(session).create(
        tool_name="querySportRecords", scope="activities", payload={}, sync_run_id=None
    )
    activity, _ = ActivityRepository(session).upsert(
        record(distance=distance), raw_payload_id=raw.id
    )
    return activity


def test_update_sets_override_and_recalculates_pace(session) -> None:
    activity = seed(session)
    repo = ActivityRepository(session)

    updated = repo.update(
        activity.id,
        {
            "sport_name": "Trote suave",
            "location": "Parque",
            "distance_meters": 10000,
            "duration_seconds": 3600,
        },
    )

    assert updated is not None
    assert updated.sport_name == "Trote suave"
    assert updated.location == "Parque"
    assert updated.avg_pace_seconds_per_km == 360
    assert updated.manual_override is True


def test_sync_preserves_edited_activity(session) -> None:
    activity = seed(session)
    repo = ActivityRepository(session)
    repo.update(activity.id, {"sport_name": "Editada", "distance_meters": 10000})

    row, created = repo.upsert(record(distance=7000), raw_payload_id=None)

    assert created is False
    assert row.id == activity.id
    assert row.sport_name == "Editada"
    assert row.distance_meters == 10000
    assert row.manual_override is True


def test_soft_delete_hides_and_sync_preserves(session) -> None:
    activity = seed(session)
    repo = ActivityRepository(session)

    assert repo.soft_delete(activity.id) is True
    assert repo.get(activity.id) is None
    rows, total = repo.list(limit=10, offset=0)
    assert rows == []
    assert total == 0

    row, created = repo.upsert(record(), raw_payload_id=None)
    assert created is False
    assert row.deleted_at is not None
    assert repo.get(activity.id) is None
    assert repo.soft_delete(activity.id) is False


def test_router_detail_patch_and_delete(session, client) -> None:
    activity = seed(session)

    detail = client.get(f"/activities/{activity.id}")
    assert detail.status_code == 200
    assert detail.json()["sport_name"] == "Outdoor Run"

    patched = client.patch(
        f"/activities/{activity.id}",
        json={
            "sport_name": "Trote editado",
            "distance_meters": 10000,
            "duration_seconds": 3600,
        },
    )
    assert patched.status_code == 200
    assert patched.json()["sport_name"] == "Trote editado"
    assert patched.json()["avg_pace_seconds_per_km"] == 360

    deleted = client.delete(f"/activities/{activity.id}")
    assert deleted.status_code == 204
    assert client.get(f"/activities/{activity.id}").status_code == 404
    assert client.get("/activities").json()["total"] == 0
    assert client.delete(f"/activities/{activity.id}").status_code == 404


def test_router_rejects_immutable_fields(session, client) -> None:
    activity = seed(session)

    response = client.patch(
        f"/activities/{activity.id}", json={"sport_type": 402}
    )
    assert response.status_code == 422

    external = client.patch(
        f"/activities/{activity.id}", json={"external_id": "otro"}
    )
    assert external.status_code == 422


def test_fit_returns_404_for_deleted_activity(session, client) -> None:
    activity = seed(session)
    ActivityFileRepository(session).upsert(
        activity_id=activity.id,
        s3_key="coros/fit/100/a-1.fit",
        size_bytes=10,
        sha256="abc",
        content_type="application/octet-stream",
    )
    ActivityRepository(session).soft_delete(activity.id)

    response = client.get(f"/activities/{activity.id}/fit")
    assert response.status_code == 404
