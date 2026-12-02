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

    async def sync_activities(self, *, days: int, include_fit: bool) -> SyncRun:
        if self.error:
            raise self.error
        return run("activities")


class FakeHealth:
    def __init__(self, error: Exception | None = None) -> None:
        self.error = error

    async def sync_health(self, *, days: int) -> SyncRun:
        if self.error:
            raise self.error
        return run("health")


class FakePlans:
    def __init__(self, error: Exception | None = None) -> None:
        self.error = error

    async def sync_plans(self, *, start_date, end_date) -> SyncRun:
        if self.error:
            raise self.error
        return run("plans")


def test_manual_sync_completes_all_scopes() -> None:
    service = ManualSyncService(FakeActivities(), FakeHealth(), FakePlans())

    result = asyncio.run(service.run())

    assert result.status == "completed"
    assert set(result.scopes) == {"activities", "health", "plans"}
    assert all(scope.status == "completed" for scope in result.scopes.values())
    assert result.scopes["activities"].run is not None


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
    async def run(self) -> ManualSyncRead:
        return ManualSyncRead(
            status="completed",
            scopes={
                "activities": ManualScopeRead(status="completed", run=None),
                "health": ManualScopeRead(status="completed", run=None),
                "plans": ManualScopeRead(status="completed", run=None),
            },
        )


def test_manual_sync_router(app, client) -> None:
    app.dependency_overrides[get_manual_sync_service] = lambda: FakeManualService()
    try:
        response = client.post("/sync/manual")
        assert response.status_code == 200
        assert response.json()["status"] == "completed"
        assert set(response.json()["scopes"]) == {"activities", "health", "plans"}
    finally:
        app.dependency_overrides.clear()
