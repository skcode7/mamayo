from __future__ import annotations

import asyncio
from datetime import UTC, datetime

from app.manual_sync.deps import get_manual_sync_service
from app.manual_sync.schemas import ManualScopeRead, ManualSyncRead
from app.manual_sync.service import ManualSyncService
from app.models import SyncRun
from app.sports.base import ActivityBatch, ActivityRecord, FitTarget
from app.sports.sync import SyncError, SyncService
from app.storage.s3 import S3Storage


def run(scope: str, status: str = "completed") -> SyncRun:
    now = datetime.now(UTC)
    return SyncRun(
        id=1,
        scope=scope,
        status=status,
        days=7,
        found=2,
        created=1,
        updated=1,
        skipped=0,
        files_downloaded=1,
        files_skipped=0,
        files_failed=0,
        warnings=[],
        error=None if status == "completed" else "fallo",
        started_at=now,
        finished_at=now,
    )


class FakeActivities:
    def __init__(self, error: Exception | None = None) -> None:
        self.error = error
        self.days: int | None = None

    async def sync_activities(self, *, days: int, include_fit: bool) -> SyncRun:
        self.days = days
        if self.error:
            raise self.error
        return run("activities")


class FakeHealth:
    def __init__(self, error: Exception | None = None) -> None:
        self.error = error
        self.days: int | None = None

    async def sync_health(self, *, days: int) -> SyncRun:
        self.days = days
        if self.error:
            raise self.error
        return run("health")


class FakePlans:
    def __init__(self, error: Exception | None = None) -> None:
        self.error = error
        self.start_date = None
        self.end_date = None

    async def sync_plans(self, *, start_date, end_date) -> SyncRun:
        self.start_date = start_date
        self.end_date = end_date
        if self.error:
            raise self.error
        return run("plans")


def test_manual_sync_completes_all_scopes() -> None:
    activities = FakeActivities()
    health = FakeHealth()
    plans = FakePlans()
    service = ManualSyncService(activities, health, plans)

    result = asyncio.run(service.run())

    assert result.status == "completed"
    assert set(result.scopes) == {"activities", "health", "plans"}
    assert all(scope.status == "completed" for scope in result.scopes.values())
    assert result.scopes["activities"].run is not None
    assert activities.days == 5
    assert health.days == 5
    assert (plans.end_date - plans.start_date).days == 14


def test_manual_sync_accepts_custom_lookback() -> None:
    activities = FakeActivities()
    health = FakeHealth()
    service = ManualSyncService(activities, health, FakePlans())

    result = asyncio.run(service.run(days=20))

    assert result.status == "completed"
    assert activities.days == 20
    assert health.days == 20


def test_manual_sync_partial_when_one_scope_fails() -> None:
    service = ManualSyncService(
        FakeActivities(), FakeHealth(error=RuntimeError("salud caída")), FakePlans()
    )

    result = asyncio.run(service.run())

    assert result.status == "partial"
    assert result.scopes["health"].status == "failed"
    assert result.scopes["health"].code == "scope_failed"
    assert "salud caída" not in (result.scopes["health"].error or "")
    assert "Intenta de nuevo" in (result.scopes["health"].error or "")
    assert result.scopes["activities"].status == "completed"
    assert result.scopes["plans"].status == "completed"


def test_manual_sync_preserves_sync_error_code() -> None:
    service = ManualSyncService(
        FakeActivities(
            error=SyncError(
                "COROS no está conectado. Vuelve a conectar la integración.",
                status_code=409,
                code="coros_not_connected",
            )
        ),
        FakeHealth(),
        FakePlans(),
    )

    result = asyncio.run(service.run())

    assert result.status == "partial"
    assert result.scopes["activities"].status == "failed"
    assert result.scopes["activities"].code == "coros_not_connected"
    assert "Vuelve a conectar" in (result.scopes["activities"].error or "")
    assert result.scopes["health"].status == "completed"


def test_manual_sync_failed_when_all_scopes_fail() -> None:
    service = ManualSyncService(
        FakeActivities(error=RuntimeError("a")),
        FakeHealth(error=RuntimeError("b")),
        FakePlans(error=RuntimeError("c")),
    )

    result = asyncio.run(service.run())

    assert result.status == "failed"
    assert all(scope.status == "failed" for scope in result.scopes.values())


def test_manual_sync_with_invalid_s3_returns_200(
    app, client, session, settings, monkeypatch
) -> None:
    def fail_client(*args, **kwargs):
        raise ValueError("Invalid endpoint")

    monkeypatch.setattr("app.storage.s3.boto3.client", fail_client)
    s3_settings = settings.model_copy(
        update={
            "s3_endpoint": "s3.example.com",
            "s3_public_endpoint": "https://s3.example.com",
            "s3_bucket": "mamayo",
            "s3_access_key": "key",
            "s3_secret_key": "secret",
            "s3_auto_create_bucket": False,
        }
    )
    storage = S3Storage(s3_settings)
    assert storage.enabled is False

    class FakeSource:
        async def fetch_activities(self, start_date, end_date) -> ActivityBatch:
            start = datetime(2026, 11, 29, 12, 0, tzinfo=UTC)
            return ActivityBatch(
                records=[
                    ActivityRecord(
                        external_id="a-1",
                        sport_type=100,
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
                ],
                skipped=0,
                raw={"ok": True},
            )

        async def fetch_activity_detail(self, target: FitTarget) -> str:
            return "Perceived Effort: Easy"

    activities = SyncService(session, s3_settings, FakeSource(), storage)
    service = ManualSyncService(activities, FakeHealth(), FakePlans())
    app.dependency_overrides[get_manual_sync_service] = lambda: service
    try:
        response = client.post("/sync/manual")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "completed"
    scope = body["scopes"]["activities"]
    assert scope["status"] == "completed"
    assert scope["run"]["created"] == 1
    assert any("S3" in warning for warning in scope["run"]["warnings"])


class FakeManualService:
    def __init__(self) -> None:
        self.days: int | None = None

    async def run(self, days: int = 5) -> ManualSyncRead:
        self.days = days
        return ManualSyncRead(
            status="completed",
            scopes={
                "activities": ManualScopeRead(status="completed", run=None),
                "health": ManualScopeRead(status="completed", run=None),
                "plans": ManualScopeRead(status="completed", run=None),
            },
        )


def test_manual_sync_router(app, client) -> None:
    fake = FakeManualService()
    app.dependency_overrides[get_manual_sync_service] = lambda: fake
    try:
        response = client.post("/sync/manual")
        assert response.status_code == 200
        assert response.json()["status"] == "completed"
        assert set(response.json()["scopes"]) == {"activities", "health", "plans"}
        assert fake.days == 5

        response = client.post("/sync/manual?days=20")
        assert response.status_code == 200
        assert fake.days == 20

        assert client.post("/sync/manual?days=0").status_code == 422
        assert client.post("/sync/manual?days=91").status_code == 422
    finally:
        app.dependency_overrides.clear()
