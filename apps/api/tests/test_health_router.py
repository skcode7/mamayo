from __future__ import annotations

from datetime import UTC, date, datetime
from types import SimpleNamespace

from app.health.deps import get_health_sync_service
from app.health.repository import HealthRepository
from app.health.sync import HealthSyncService
from app.sports.sync import SyncError


class FakeService:
    def __init__(self, run=None, error: SyncError | None = None) -> None:
        self.run = run
        self.error = error

    async def sync_health(self, *, days: int):
        if self.error:
            raise self.error
        return self.run


def sample_run() -> SimpleNamespace:
    now = datetime(2026, 11, 29, 12, 0, tzinfo=UTC)
    return SimpleNamespace(
        id=1,
        scope="health",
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


def seed(session) -> None:
    repo = HealthRepository(session)
    repo.upsert_daily(date(2026, 11, 29), {"steps": 1000, "hrv_avg_ms": 70})
    repo.upsert_daily(date(2026, 11, 28), {"steps": 2000})


def test_sync_health_endpoint(app, client) -> None:
    app.dependency_overrides[get_health_sync_service] = lambda: FakeService(sample_run())
    try:
        response = client.post("/integrations/coros/sync/health?days=7")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["scope"] == "health"


def test_sync_health_validates_days(client) -> None:
    assert client.post("/integrations/coros/sync/health?days=0").status_code == 422


def test_sync_health_maps_not_connected(app, client) -> None:
    app.dependency_overrides[get_health_sync_service] = lambda: FakeService(
        error=SyncError(
            "COROS no está conectado. Vuelve a conectar la integración.",
            status_code=409,
            code="coros_not_connected",
        )
    )
    try:
        response = client.post("/integrations/coros/sync/health")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 409
    assert response.headers["X-Error-Code"] == "coros_not_connected"
    assert "Vuelve a conectar" in response.json()["detail"]


def test_health_daily_endpoint(session, client) -> None:
    seed(session)
    response = client.get("/health/daily?limit=10")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert body["items"][0]["date"] == "2026-11-29"
    assert "raw_payload" not in str(body)


def test_health_hrv_endpoint(session, client) -> None:
    seed(session)
    response = client.get("/health/hrv?limit=10")

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["hrv_avg_ms"] == 70
