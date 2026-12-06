from __future__ import annotations

import asyncio
import hashlib
from datetime import UTC, datetime, timedelta

import httpx
import pytest
from sqlalchemy import func, select

from app.coros.tokens import CorosNotConnectedError
from app.models import (
    Activity,
    ActivityFile,
    ActivityFitMetrics,
    CorosRawPayload,
    SyncRun,
)
from app.sports.base import ActivityBatch, ActivityRecord, FitTarget
from app.sports.coros import FitQuotaExceeded, McpError
from app.sports.fit_metrics import PARSER_VERSION, ParsedFitMetrics
from app.sports.repository import FitMetricsRepository, SyncRunRepository
from app.sports.sync import SyncError, SyncService


def record(external_id: str, distance: int = 5000) -> ActivityRecord:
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


class FakeSource:
    def __init__(
        self,
        records: list[ActivityRecord],
        *,
        error: Exception | None = None,
        quota: bool = False,
        url: str | None = "https://s3.coros.com/file.fit",
        skipped: int = 0,
        detail_text: str = "Perceived Effort: Easy",
        detail_error: Exception | None = None,
    ) -> None:
        self.records = records
        self.error = error
        self.quota = quota
        self.url = url
        self.skipped = skipped
        self.detail_text = detail_text
        self.detail_error = detail_error
        self.detail_calls: list[FitTarget] = []

    async def fetch_activities(self, start_date, end_date) -> ActivityBatch:
        if self.error:
            raise self.error
        return ActivityBatch(records=self.records, skipped=self.skipped, raw={"ok": True})

    async def fetch_fit_urls(self, targets: list[FitTarget]) -> dict[FitTarget, str]:
        if self.quota:
            raise FitQuotaExceeded("cuota")
        if not self.url:
            return {}
        return {target: self.url for target in targets}

    async def fetch_activity_detail(self, target: FitTarget) -> str:
        self.detail_calls.append(target)
        if self.detail_error:
            raise self.detail_error
        return self.detail_text


class FakeS3:
    def __init__(
        self,
        *,
        enabled: bool = True,
        unavailable_reason: str | None = None,
    ) -> None:
        self.enabled = enabled
        self.unavailable_reason = (
            unavailable_reason
            if unavailable_reason is not None
            else ("" if enabled else "S3 no configurado.")
        )
        self.objects: dict[str, bytes] = {}

    def ensure_bucket(self) -> None:
        return None

    def exists(self, key: str) -> bool:
        return key in self.objects

    def put_bytes(self, key: str, data: bytes, content_type: str) -> tuple[int, str]:
        self.objects[key] = data
        return len(data), hashlib.sha256(data).hexdigest()

    def get_bytes(self, key: str) -> bytes:
        return self.objects[key]

    def presigned_url(self, key: str, expires_in: int = 300) -> str:
        return f"https://s3.test/{key}"


def fit_client() -> httpx.AsyncClient:
    return httpx.AsyncClient(
        transport=httpx.MockTransport(lambda request: httpx.Response(200, content=b"fit"))
    )


def failing_fit_client() -> httpx.AsyncClient:
    return httpx.AsyncClient(
        transport=httpx.MockTransport(lambda request: httpx.Response(500))
    )


def run_sync(service: SyncService, days: int = 7):
    return asyncio.run(service.sync_activities(days=days))


def test_sync_imports_activities_and_fits(session, settings) -> None:
    source = FakeSource([record("a-1"), record("a-2")])
    s3 = FakeS3()

    run = asyncio.run(
        SyncService(session, settings, source, s3, http_client=fit_client()).sync_activities(
            days=7
        )
    )

    assert run.status == "completed"
    assert run.found == 2
    assert run.created == 2
    assert run.files_downloaded == 2
    assert session.scalar(select(func.count()).select_from(Activity)) == 2
    assert session.scalar(select(func.count()).select_from(ActivityFile)) == 2
    assert session.scalar(select(func.count()).select_from(CorosRawPayload)) == 1


def test_second_sync_is_idempotent_and_skips_fits(session, settings) -> None:
    source = FakeSource([record("a-1")])
    s3 = FakeS3()
    service = SyncService(session, settings, source, s3, http_client=fit_client())

    run_sync(service)
    run = run_sync(service)

    assert run.created == 0
    assert run.updated == 1
    assert run.files_skipped == 1
    assert session.scalar(select(func.count()).select_from(Activity)) == 1
    assert session.scalar(select(func.count()).select_from(ActivityFile)) == 1


def test_existing_fit_without_metrics_is_reparsed(
    session, settings, monkeypatch
) -> None:
    source = FakeSource([record("a-1")])
    s3 = FakeS3()
    service = SyncService(session, settings, source, s3, http_client=fit_client())
    monkeypatch.setattr(
        "app.sports.sync.parse_fit_bytes",
        lambda data: ParsedFitMetrics(
            summary={"avg_hr": 140},
            laps=[],
            sets=[{"block": "trabajo", "category": "squat"}],
            splits=[],
            structure={"blocks": []},
            series={"heart_rate_minutes": []},
        ),
    )

    run_sync(service)
    session.query(ActivityFitMetrics).delete()
    session.commit()
    source.url = None

    second = run_sync(service)

    row = session.scalar(select(ActivityFitMetrics))
    assert second.files_downloaded == 0
    assert second.files_skipped == 1
    assert row is not None
    assert row.status == "parsed"
    assert row.sets == [{"block": "trabajo", "category": "squat"}]


def test_missing_s3_object_is_redownloaded(session, settings) -> None:
    source = FakeSource([record("a-1")])
    s3 = FakeS3()
    service = SyncService(session, settings, source, s3, http_client=fit_client())

    run_sync(service)
    s3.objects.clear()
    run = run_sync(service)

    assert run.files_downloaded == 1
    assert run.files_skipped == 0
    assert session.scalar(select(func.count()).select_from(ActivityFile)) == 1


def test_fit_download_error_does_not_fail_sync(session, settings) -> None:
    source = FakeSource([record("a-1")])
    s3 = FakeS3()

    run = asyncio.run(
        SyncService(
            session, settings, source, s3, http_client=failing_fit_client()
        ).sync_activities(days=7)
    )

    assert run.status == "completed"
    assert run.created == 1
    assert run.files_failed == 1
    assert run.warnings


def test_quota_does_not_abort_activities(session, settings) -> None:
    source = FakeSource([record("a-1")], quota=True)
    s3 = FakeS3()

    run = run_sync(SyncService(session, settings, source, s3, http_client=fit_client()))

    assert run.status == "completed"
    assert run.created == 1
    assert run.files_failed == 1
    assert run.warnings
    assert session.scalar(select(func.count()).select_from(Activity)) == 1


def test_not_connected_maps_to_409(session, settings) -> None:
    source = FakeSource([], error=CorosNotConnectedError("sin conexión"))
    service = SyncService(session, settings, source, FakeS3())

    with pytest.raises(SyncError) as excinfo:
        run_sync(service)

    assert excinfo.value.status_code == 409
    assert excinfo.value.code == "coros_not_connected"
    assert "Vuelve a conectar" in str(excinfo.value)
    run = session.scalar(select(SyncRun))
    assert run.status == "failed"


def test_mcp_error_maps_to_502(session, settings) -> None:
    source = FakeSource([], error=McpError("fallo"))
    service = SyncService(session, settings, source, FakeS3())

    with pytest.raises(SyncError) as excinfo:
        run_sync(service)

    assert excinfo.value.status_code == 502
    assert excinfo.value.code == "coros_unavailable"
    assert session.scalar(select(SyncRun)).status == "failed"


def test_unexpected_error_maps_to_500_without_internal_detail(
    session, settings
) -> None:
    source = FakeSource([], error=ValueError("detalle interno secreto"))
    service = SyncService(session, settings, source, FakeS3())

    with pytest.raises(SyncError) as excinfo:
        run_sync(service)

    assert excinfo.value.status_code == 500
    assert excinfo.value.code == "sync_failed"
    assert "detalle interno secreto" not in str(excinfo.value)
    run = session.scalar(select(SyncRun))
    assert run.status == "failed"
    assert "detalle interno secreto" not in (run.error or "")


def test_s3_disabled_warns_without_failing(session, settings) -> None:
    source = FakeSource([record("a-1")])
    s3 = FakeS3(enabled=False)

    run = run_sync(SyncService(session, settings, source, s3, http_client=fit_client()))

    assert run.status == "completed"
    assert run.created == 1
    assert run.files_downloaded == 0
    assert run.warnings


def test_invalid_s3_config_warns_without_failing(session, settings) -> None:
    source = FakeSource([record("a-1")])
    s3 = FakeS3(
        enabled=False,
        unavailable_reason=(
            "Configuración S3 inválida; revisa S3_ENDPOINT y S3_REGION."
        ),
    )

    run = run_sync(SyncService(session, settings, source, s3, http_client=fit_client()))

    assert run.status == "completed"
    assert run.created == 1
    assert session.scalar(select(func.count()).select_from(Activity)) == 1
    assert run.warnings
    assert any("S3_ENDPOINT" in warning for warning in run.warnings)
    assert any("FIT omitido" in warning for warning in run.warnings)


def test_sync_stores_fit_metrics(session, settings, monkeypatch) -> None:
    monkeypatch.setattr(
        "app.sports.sync.parse_fit_bytes",
        lambda data: ParsedFitMetrics(
            summary={"avg_hr": 140},
            laps=[{"message_index": 0}],
            sets=[],
            splits=[],
            structure={"blocks": []},
            series={"heart_rate_minutes": []},
        ),
    )
    source = FakeSource([record("a-1")])

    run = run_sync(
        SyncService(session, settings, source, FakeS3(), http_client=fit_client())
    )

    row = session.scalar(select(ActivityFitMetrics))
    assert run.status == "completed"
    assert row is not None
    assert row.status == "parsed"
    assert row.summary == {"avg_hr": 140}
    assert row.laps == [{"message_index": 0}]
    assert row.series == {"heart_rate_minutes": []}


def test_stale_parser_version_is_reparsed_from_s3(
    session, settings, monkeypatch
) -> None:
    source = FakeSource([record("a-1")])
    s3 = FakeS3()
    series = {
        "heart_rate_minutes": [
            {"at": "2026-11-29T12:00:00+00:00", "samples": 60, "avg": 140.0, "min": 130, "max": 150}
        ]
    }
    monkeypatch.setattr(
        "app.sports.sync.parse_fit_bytes",
        lambda data: ParsedFitMetrics(
            summary={"avg_hr": 140},
            laps=[],
            sets=[],
            splits=[],
            structure={"blocks": []},
            series=series,
        ),
    )
    service = SyncService(session, settings, source, s3, http_client=fit_client())

    run_sync(service)
    row = session.scalar(select(ActivityFitMetrics))
    row.parser_version = PARSER_VERSION - 1
    row.series = None
    session.commit()
    source.url = None

    second = run_sync(service)

    row = session.scalar(select(ActivityFitMetrics))
    assert second.files_downloaded == 0
    assert second.files_skipped == 1
    assert row.parser_version == PARSER_VERSION
    assert row.series == series


def test_invalid_fit_stores_failed_metrics_without_aborting(
    session, settings, monkeypatch
) -> None:
    def broken(data):
        raise ValueError("FIT inválido")

    monkeypatch.setattr("app.sports.sync.parse_fit_bytes", broken)
    source = FakeSource([record("a-1")])

    run = run_sync(
        SyncService(session, settings, source, FakeS3(), http_client=fit_client())
    )

    row = session.scalar(select(ActivityFitMetrics))
    assert run.status == "completed"
    assert row is not None
    assert row.status == "failed"
    assert "FIT inválido" in row.error
    assert any("métricas FIT" in warning for warning in run.warnings)


def test_sync_stores_coros_detail(session, settings) -> None:
    source = FakeSource([record("a-1")])

    run = run_sync(
        SyncService(session, settings, source, FakeS3(), http_client=fit_client())
    )

    activity = session.scalar(select(Activity))
    assert run.status == "completed"
    assert activity is not None
    assert activity.coros_detail["parsed"]["perceived_effort"] == "Easy"
    assert activity.coros_detail["raw"] == "Perceived Effort: Easy"
    assert source.detail_calls == [FitTarget("a-1", 100)]


def test_detail_failure_does_not_abort_sync(session, settings) -> None:
    source = FakeSource([record("a-1")], detail_error=McpError("detalle caído"))

    run = run_sync(
        SyncService(session, settings, source, FakeS3(), http_client=fit_client())
    )

    assert run.status == "completed"
    assert any("detalle de COROS" in warning for warning in run.warnings)


def test_detail_sync_is_capped(session, settings) -> None:
    source = FakeSource([record(f"a-{index}") for index in range(11)])

    run = run_sync(
        SyncService(session, settings, source, FakeS3(), http_client=fit_client())
    )

    assert run.status == "completed"
    assert len(source.detail_calls) == 10
    assert any("detalle" in warning for warning in run.warnings)
    assert session.scalar(select(func.count()).select_from(Activity)) == 11
