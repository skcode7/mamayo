from __future__ import annotations

import asyncio
from datetime import UTC, datetime

from app.manual_sync.deps import get_manual_sync_service
from app.manual_sync.schemas import ManualScopeRead, ManualSyncRead
from app.manual_sync.service import ManualSyncService
from app.models import SyncRun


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
    assert "salud caída" in result.scopes["health"].error
    assert result.scopes["activities"].status == "completed"
    assert result.scopes["plans"].status == "completed"


def test_manual_sync_failed_when_all_scopes_fail() -> None:
    service = ManualSyncService(
        FakeActivities(error=RuntimeError("a")),
        FakeHealth(error=RuntimeError("b")),
        FakePlans(error=RuntimeError("c")),
    )

    result = asyncio.run(service.run())

    assert result.status == "failed"
    assert all(scope.status == "failed" for scope in result.scopes.values())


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
