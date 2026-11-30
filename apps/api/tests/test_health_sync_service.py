from __future__ import annotations

import asyncio
from datetime import date

import pytest
from sqlalchemy import func, select

from app.coros.tokens import CorosNotConnectedError
from app.coros.mcp import McpError
from app.health.base import HealthBatch
from app.health.sync import HealthSyncService
from app.models import CorosRawPayload, HealthDaily, HealthTimeseries, SyncRun
from app.sports.sync import SyncError


class FakeSource:
    def __init__(self, batch: HealthBatch | None = None, error: Exception | None = None) -> None:
        self.batch = batch
        self.error = error

    async def fetch_health(self, start_date, end_date) -> HealthBatch:
        if self.error:
            raise self.error
        return self.batch


def batch() -> HealthBatch:
    return HealthBatch(
        daily={date(2026, 11, 29): {"steps": 1000, "sleep_score": 88}},
        timeseries={(date(2026, 11, 29), "sleep_hrv"): {"text": "serie"}},
        raw={"queryDailyHealthData": [{"isError": False}]},
        warnings=[],
    )


def run_sync(service: HealthSyncService, days: int = 7):
    return asyncio.run(service.sync_health(days=days))


def test_sync_health_persists(session, settings) -> None:
    run = run_sync(HealthSyncService(session, settings, FakeSource(batch())))

    assert run.status == "completed"
    assert run.scope == "health"
    assert run.found == 1
    assert run.created == 1
    assert session.scalar(select(func.count()).select_from(HealthDaily)) == 1
    assert session.scalar(select(func.count()).select_from(HealthTimeseries)) == 1
    assert session.scalar(select(func.count()).select_from(CorosRawPayload)) == 1


def test_second_sync_updates_without_duplicates(session, settings) -> None:
    service = HealthSyncService(session, settings, FakeSource(batch()))
    run_sync(service)
    run = run_sync(service)

    assert run.created == 0
    assert run.updated == 1
    assert session.scalar(select(func.count()).select_from(HealthDaily)) == 1
    assert session.scalar(select(func.count()).select_from(HealthTimeseries)) == 1


def test_not_connected_returns_409(session, settings) -> None:
    service = HealthSyncService(
        session, settings, FakeSource(error=CorosNotConnectedError("sin conexión"))
    )
    with pytest.raises(SyncError) as excinfo:
        run_sync(service)

    assert excinfo.value.status_code == 409
    assert session.scalar(select(SyncRun)).status == "failed"


def test_mcp_error_returns_502(session, settings) -> None:
    service = HealthSyncService(session, settings, FakeSource(error=McpError("fallo")))
    with pytest.raises(SyncError) as excinfo:
        run_sync(service)

    assert excinfo.value.status_code == 502
    assert session.scalar(select(SyncRun)).status == "failed"
