from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

from app.sports.base import ActivityRecord
from app.sports.repository import (
    ActivityFileRepository,
    ActivityRepository,
    FitMetricsRepository,
    RawPayloadRepository,
    SyncRunRepository,
)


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


def test_upsert_is_idempotent(session) -> None:
    raw = RawPayloadRepository(session).create(
        tool_name="querySportRecords", scope="activities", payload={"ok": True}, sync_run_id=None
    )
    repo = ActivityRepository(session)

    first, created = repo.upsert(record(), raw_payload_id=raw.id)
    second, created_again = repo.upsert(record(distance=6000), raw_payload_id=raw.id)

    assert created is True
    assert created_again is False
    assert second.id == first.id
    assert second.distance_meters == 6000


def test_list_filters_and_pagination(session) -> None:
    raw = RawPayloadRepository(session).create(
        tool_name="querySportRecords", scope="activities", payload={}, sync_run_id=None
    )
    repo = ActivityRepository(session)
    repo.upsert(record("a-1", 5000), raw_payload_id=raw.id)
    repo.upsert(record("a-2", 7000), raw_payload_id=raw.id)

    rows, total = repo.list(limit=1, offset=0)
    assert total == 2
    assert len(rows) == 1

    rows, total = repo.list(
        limit=10,
        offset=0,
        from_date=date(2026, 11, 29),
        to_date=date(2026, 11, 29),
        sport_type=100,
    )
    assert total == 2

    rows, total = repo.list(limit=10, offset=0, sport_type=999)
    assert total == 0
    assert rows == []


def test_activity_file_round_trip(session) -> None:
    raw = RawPayloadRepository(session).create(
        tool_name="querySportRecords", scope="activities", payload={}, sync_run_id=None
    )
    activity, _ = ActivityRepository(session).upsert(record(), raw_payload_id=raw.id)
    files = ActivityFileRepository(session)

    row = files.upsert(
        activity_id=activity.id,
        s3_key="coros/fit/100/a-1.fit",
        size_bytes=10,
        sha256="abc",
        content_type="application/octet-stream",
    )
    assert files.get_for_activity(activity.id).s3_key == row.s3_key
    assert files.delete_for_activity(activity.id) is True
    assert files.get_for_activity(activity.id) is None


def test_fit_metrics_upsert_does_not_duplicate(session) -> None:
    raw = RawPayloadRepository(session).create(
        tool_name="querySportRecords", scope="activities", payload={}, sync_run_id=None
    )
    activity, _ = ActivityRepository(session).upsert(record(), raw_payload_id=raw.id)
    repo = FitMetricsRepository(session)

    first = repo.upsert(
        activity_id=activity.id,
        status="parsed",
        parser_version=1,
        summary={"avg_hr": 140},
        laps=[],
        sets=[],
        splits=[],
        structure={"blocks": []},
        error=None,
    )
    second = repo.upsert(
        activity_id=activity.id,
        status="parsed",
        parser_version=2,
        summary={"avg_hr": 150},
        laps=[],
        sets=[],
        splits=[],
        structure={"blocks": []},
        error=None,
    )

    assert second.id == first.id
    assert second.parser_version == 2
    assert second.summary == {"avg_hr": 150}


def test_coros_detail_is_stored_without_overriding_manual_fields(session) -> None:
    raw = RawPayloadRepository(session).create(
        tool_name="querySportRecords", scope="activities", payload={}, sync_run_id=None
    )
    activity, _ = ActivityRepository(session).upsert(record(), raw_payload_id=raw.id)
    repo = ActivityRepository(session)

    repo.set_coros_detail(activity.id, {"parsed": {"perceived_effort": "Easy"}})

    stored = repo.get(activity.id)
    assert stored is not None
    assert stored.coros_detail == {"parsed": {"perceived_effort": "Easy"}}
    assert stored.manual_override is False


def test_sync_run_lifecycle(session) -> None:
    runs = SyncRunRepository(session)
    run = runs.start(scope="activities", days=7)
    assert run.status == "running"

    finished = runs.finish(
        run,
        found=3,
        created=2,
        updated=1,
        skipped=0,
        files_downloaded=1,
        warnings=["aviso"],
    )
    assert finished.status == "completed"
    assert finished.finished_at is not None
    assert finished.created == 2
    assert finished.warnings == ["aviso"]

    failed = runs.fail(run, "error")
    assert failed.status == "failed"
    assert failed.error == "error"
