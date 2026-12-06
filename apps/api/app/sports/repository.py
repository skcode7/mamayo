from __future__ import annotations

from datetime import UTC, date, datetime, time, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from ..models import (
    Activity,
    ActivityFile,
    ActivityFitMetrics,
    CorosRawPayload,
    SyncRun,
)
from ..time import utcnow
from .base import ActivityRecord


class ActivityRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def upsert(
        self, record: ActivityRecord, *, raw_payload_id: int | None
    ) -> tuple[Activity, bool]:
        row = self.session.scalar(
            select(Activity).where(
                Activity.external_id == record.external_id,
                Activity.sport_type == record.sport_type,
            )
        )
        created = row is None
        if row is None:
            row = Activity(
                external_id=record.external_id,
                sport_type=record.sport_type,
                sport_name=record.sport_name,
            )
            self.session.add(row)
        elif row.manual_override or row.deleted_at is not None:
            return row, False

        row.sport_name = record.sport_name
        row.location = record.location
        row.started_at = record.started_at
        row.ended_at = record.ended_at
        row.duration_seconds = record.duration_seconds
        row.distance_meters = record.distance_meters
        row.avg_pace_seconds_per_km = record.avg_pace_seconds_per_km
        row.avg_hr = record.avg_hr
        row.calories = record.calories
        row.sets = record.sets
        row.raw_payload_id = raw_payload_id
        row.updated_at = utcnow()
        self.session.commit()
        self.session.refresh(row)
        return row, created

    def update(self, activity_id: int, values: dict) -> Activity | None:
        row = self.get(activity_id)
        if row is None:
            return None
        allowed = {
            "sport_name",
            "location",
            "started_at",
            "ended_at",
            "duration_seconds",
            "distance_meters",
            "avg_hr",
            "calories",
            "sets",
        }
        for key, value in values.items():
            if key in allowed:
                setattr(row, key, value)
        if "distance_meters" in values or "duration_seconds" in values:
            if row.distance_meters and row.duration_seconds:
                row.avg_pace_seconds_per_km = round(
                    row.duration_seconds / (row.distance_meters / 1000)
                )
            else:
                row.avg_pace_seconds_per_km = None
        row.manual_override = True
        row.updated_at = utcnow()
        self.session.commit()
        self.session.refresh(row)
        return row

    def set_coros_detail(self, activity_id: int, detail: dict) -> None:
        row = self.get(activity_id)
        if row is None:
            return
        row.coros_detail = detail
        row.updated_at = utcnow()
        self.session.commit()

    def soft_delete(self, activity_id: int) -> bool:
        row = self.get(activity_id)
        if row is None:
            return False
        row.deleted_at = utcnow()
        row.updated_at = utcnow()
        self.session.commit()
        return True

    def list(
        self,
        *,
        limit: int,
        offset: int,
        from_date: date | None = None,
        to_date: date | None = None,
        sport_type: int | None = None,
    ) -> tuple[list[Activity], int]:
        filters = [Activity.deleted_at.is_(None)]
        if from_date is not None:
            filters.append(
                Activity.started_at
                >= datetime.combine(from_date, time.min, tzinfo=UTC)
            )
        if to_date is not None:
            filters.append(
                Activity.started_at
                < datetime.combine(to_date + timedelta(days=1), time.min, tzinfo=UTC)
            )
        if sport_type is not None:
            filters.append(Activity.sport_type == sport_type)

        total = self.session.scalar(
            select(func.count()).select_from(Activity).where(*filters)
        )
        rows = self.session.scalars(
            select(Activity)
            .where(*filters)
            .options(selectinload(Activity.file))
            .order_by(Activity.started_at.desc(), Activity.id.desc())
            .limit(limit)
            .offset(offset)
        ).all()
        return list(rows), int(total or 0)

    def get(self, activity_id: int) -> Activity | None:
        return self.session.scalar(
            select(Activity)
            .where(Activity.id == activity_id, Activity.deleted_at.is_(None))
            .options(selectinload(Activity.file))
        )

    def delete_all(self) -> None:
        self.session.query(Activity).delete()
        self.session.commit()

    def get_by_external(self, external_id: str, sport_type: int) -> Activity | None:
        return self.session.scalar(
            select(Activity).where(
                Activity.external_id == external_id,
                Activity.sport_type == sport_type,
            )
        )


class FitMetricsRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, activity_id: int) -> ActivityFitMetrics | None:
        return self.session.scalar(
            select(ActivityFitMetrics).where(
                ActivityFitMetrics.activity_id == activity_id
            )
        )

    def upsert(
        self,
        *,
        activity_id: int,
        status: str,
        parser_version: int,
        summary: dict | None,
        laps: list | None,
        sets: list | None,
        splits: list | None,
        structure: dict | None,
        error: str | None,
        series: dict | None = None,
    ) -> ActivityFitMetrics:
        row = self.get(activity_id)
        if row is None:
            row = ActivityFitMetrics(activity_id=activity_id)
            self.session.add(row)
        row.status = status
        row.parser_version = parser_version
        row.summary = summary
        row.laps = laps
        row.sets = sets
        row.splits = splits
        row.structure = structure
        row.series = series
        row.error = error
        row.parsed_at = utcnow() if status == "parsed" else None
        self.session.commit()
        self.session.refresh(row)
        return row


class ActivityFileRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_for_activity(self, activity_id: int) -> ActivityFile | None:
        return self.session.scalar(
            select(ActivityFile).where(ActivityFile.activity_id == activity_id)
        )

    def upsert(
        self,
        *,
        activity_id: int,
        s3_key: str,
        size_bytes: int,
        sha256: str,
        content_type: str,
    ) -> ActivityFile:
        row = self.get_for_activity(activity_id)
        if row is None:
            row = ActivityFile(activity_id=activity_id, s3_key=s3_key)
            self.session.add(row)
        row.s3_key = s3_key
        row.size_bytes = size_bytes
        row.sha256 = sha256
        row.content_type = content_type
        row.downloaded_at = utcnow()
        self.session.commit()
        self.session.refresh(row)
        return row

    def delete_for_activity(self, activity_id: int) -> bool:
        row = self.get_for_activity(activity_id)
        if row is None:
            return False
        self.session.delete(row)
        self.session.commit()
        return True


class RawPayloadRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(
        self,
        *,
        tool_name: str,
        scope: str,
        payload: dict,
        sync_run_id: int | None,
    ) -> CorosRawPayload:
        row = CorosRawPayload(
            tool_name=tool_name,
            scope=scope,
            payload=payload,
            sync_run_id=sync_run_id,
        )
        self.session.add(row)
        self.session.commit()
        self.session.refresh(row)
        return row


class SyncRunRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def start(self, *, scope: str, days: int) -> SyncRun:
        row = SyncRun(scope=scope, days=days, status="running")
        self.session.add(row)
        self.session.commit()
        self.session.refresh(row)
        return row

    def finish(
        self,
        run: SyncRun,
        *,
        found: int,
        created: int,
        updated: int,
        skipped: int,
        files_downloaded: int = 0,
        files_skipped: int = 0,
        files_failed: int = 0,
        warnings: list[str] | None = None,
        status: str = "completed",
    ) -> SyncRun:
        run.status = status
        run.found = found
        run.created = created
        run.updated = updated
        run.skipped = skipped
        run.files_downloaded = files_downloaded
        run.files_skipped = files_skipped
        run.files_failed = files_failed
        run.warnings = warnings or []
        run.finished_at = utcnow()
        self.session.commit()
        self.session.refresh(run)
        return run

    def fail(self, run: SyncRun, error: str) -> SyncRun:
        run.status = "failed"
        run.error = error
        run.finished_at = utcnow()
        self.session.commit()
        self.session.refresh(run)
        return run
