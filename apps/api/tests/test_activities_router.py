from __future__ import annotations

from datetime import UTC, datetime
from types import SimpleNamespace

from sqlalchemy import select

from app.models import Activity, ActivityFile
from app.sports.base import ActivityRecord
from app.sports.deps import get_s3_storage, get_sync_service
from app.sports.repository import ActivityFileRepository, ActivityRepository, RawPayloadRepository
from app.sports.sync import SyncError
from app.storage.s3 import S3NotConfigured


class FakeSyncService:
    def __init__(self, run=None, error: SyncError | None = None) -> None:
        self.run = run
        self.error = error

    async def sync_activities(self, *, days: int, include_fit: bool):
        if self.error:
            raise self.error
        return self.run


class FakeS3:
    enabled = True

    def presigned_url(self, key: str, expires_in: int = 300) -> str:
        return f"https://s3.test/{key}"


def sample_run() -> SimpleNamespace:
    now = datetime(2026, 11, 29, 12, 0, tzinfo=UTC)
    return SimpleNamespace(
        id=1,
        scope="activities",
        status="completed",
        days=7,
        found=1,
        created=1,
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


def seed_activity(session, external_id: str = "a-1", sport_type: int = 100):
    raw = RawPayloadRepository(session).create(
        tool_name="querySportRecords", scope="activities", payload={}, sync_run_id=None
    )
    start = datetime(2026, 11, 29, 12, 0, tzinfo=UTC)
    record = ActivityRecord(
        external_id=external_id,
        sport_type=sport_type,
        sport_name="Outdoor Run",
        location="Test",
        started_at=start,
        ended_at=start,
        duration_seconds=1800,
        distance_meters=5000,
        avg_pace_seconds_per_km=360,
        avg_hr=140,
        calories=300,
        sets=None,
    )
    activity, _ = ActivityRepository(session).upsert(record, raw_payload_id=raw.id)
    return activity


def test_sync_endpoint_returns_summary(app, client) -> None:
    app.dependency_overrides[get_sync_service] = lambda: FakeSyncService(sample_run())
    try:
        response = client.post("/integrations/coros/sync?days=7")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    body = response.json()
    assert body["created"] == 1
    assert body["scope"] == "activities"


def test_sync_endpoint_validates_days(client) -> None:
    response = client.post("/integrations/coros/sync?days=0")
    assert response.status_code == 422


def test_sync_endpoint_maps_not_connected(app, client) -> None:
    app.dependency_overrides[get_sync_service] = lambda: FakeSyncService(
        error=SyncError(
            "COROS no está conectado. Vuelve a conectar la integración.",
            status_code=409,
            code="coros_not_connected",
        )
    )
    try:
        response = client.post("/integrations/coros/sync")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 409
    assert response.headers["X-Error-Code"] == "coros_not_connected"
    assert "Vuelve a conectar" in response.json()["detail"]


def test_list_activities(session, client) -> None:
    first = seed_activity(session, "a-1", 100)
    seed_activity(session, "a-2", 402)

    response = client.get("/activities?limit=10&offset=0")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert body["items"][0]["has_fit_file"] is False
    assert "raw_payload" not in body["items"][0]
    assert "access_token" not in str(body)


def test_list_activities_filters_by_sport(session, client) -> None:
    seed_activity(session, "a-1", 100)
    seed_activity(session, "a-2", 402)

    response = client.get("/activities?sport_type=402")

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["sport_type"] == 402


def test_fit_url_endpoint(app, session, client) -> None:
    activity = seed_activity(session)
    ActivityFileRepository(session).upsert(
        activity_id=activity.id,
        s3_key="coros/fit/100/a-1.fit",
        size_bytes=3,
        sha256="abc",
        content_type="application/octet-stream",
    )
    app.dependency_overrides[get_s3_storage] = lambda: FakeS3()
    try:
        response = client.get(f"/activities/{activity.id}/fit")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["expires_in"] == 300
    assert "coros/fit/100/a-1.fit" in response.json()["url"]


def test_fit_url_missing_returns_404(session, client) -> None:
    activity = seed_activity(session)
    response = client.get(f"/activities/{activity.id}/fit")
    assert response.status_code == 404


def test_fit_url_returns_503_when_s3_unavailable(app, session, client) -> None:
    activity = seed_activity(session)
    ActivityFileRepository(session).upsert(
        activity_id=activity.id,
        s3_key="coros/fit/100/a-1.fit",
        size_bytes=3,
        sha256="abc",
        content_type="application/octet-stream",
    )

    class UnavailableS3:
        enabled = False
        unavailable_reason = (
            "Configuración S3 inválida; revisa S3_ENDPOINT y S3_REGION."
        )

        def presigned_url(self, key: str, expires_in: int = 300) -> str:
            raise S3NotConfigured(self.unavailable_reason)

    app.dependency_overrides[get_s3_storage] = lambda: UnavailableS3()
    try:
        response = client.get(f"/activities/{activity.id}/fit")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 503
    assert "S3_ENDPOINT" in response.json()["detail"]
    assert "access_key" not in str(response.json())
