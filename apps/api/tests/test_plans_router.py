from __future__ import annotations

from datetime import UTC, date, datetime
from types import SimpleNamespace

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
    assert "raw_payload" not in str(body)
