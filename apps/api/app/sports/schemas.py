from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from ..models import Activity, ActivityFitMetrics, SyncRun


class ActivityRead(BaseModel):
    id: int
    sport_type: int
    sport_name: str
    location: str | None
    started_at: datetime | None
    ended_at: datetime | None
    duration_seconds: int | None
    distance_meters: int | None
    avg_pace_seconds_per_km: int | None
    avg_hr: int | None
    calories: int | None
    sets: int | None
    source: str
    has_fit_file: bool

    @classmethod
    def from_activity(cls, activity: Activity) -> ActivityRead:
        return cls(
            id=activity.id,
            sport_type=activity.sport_type,
            sport_name=activity.sport_name,
            location=activity.location,
            started_at=activity.started_at,
            ended_at=activity.ended_at,
            duration_seconds=activity.duration_seconds,
            distance_meters=activity.distance_meters,
            avg_pace_seconds_per_km=activity.avg_pace_seconds_per_km,
            avg_hr=activity.avg_hr,
            calories=activity.calories,
            sets=activity.sets,
            source=activity.source,
            has_fit_file=activity.file is not None,
        )


class ActivityList(BaseModel):
    items: list[ActivityRead]
    total: int
    limit: int
    offset: int


class ActivityUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sport_name: str | None = Field(default=None, min_length=1, max_length=128)
    location: str | None = Field(default=None, max_length=255)
    started_at: datetime | None = None
    ended_at: datetime | None = None
    duration_seconds: int | None = Field(default=None, ge=0)
    distance_meters: int | None = Field(default=None, ge=0)
    avg_hr: int | None = Field(default=None, ge=0)
    calories: int | None = Field(default=None, ge=0)
    sets: int | None = Field(default=None, ge=0)


class SyncRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    scope: str
    status: str
    days: int
    found: int
    created: int
    updated: int
    skipped: int
    files_downloaded: int
    files_skipped: int
    files_failed: int
    warnings: list[str] | None
    error: str | None
    started_at: datetime
    finished_at: datetime | None

    @classmethod
    def from_run(cls, run: SyncRun) -> SyncRead:
        return cls(
            id=run.id,
            scope=run.scope,
            status=run.status,
            days=run.days,
            found=run.found,
            created=run.created,
            updated=run.updated,
            skipped=run.skipped,
            files_downloaded=run.files_downloaded,
            files_skipped=run.files_skipped,
            files_failed=run.files_failed,
            warnings=run.warnings,
            error=run.error,
            started_at=run.started_at,
            finished_at=run.finished_at,
        )


class FitUrlRead(BaseModel):
    url: str
    expires_in: int


class FitMetricsRead(BaseModel):
    activity_id: int
    status: str
    parser_version: int
    summary: dict | None
    laps: list[dict] | None
    sets: list[dict] | None
    splits: list[dict] | None
    structure: dict | None
    series: dict | None
    error: str | None
    parsed_at: datetime | None

    @classmethod
    def from_row(cls, row: ActivityFitMetrics) -> FitMetricsRead:
        return cls(
            activity_id=row.activity_id,
            status=row.status,
            parser_version=row.parser_version,
            summary=row.summary,
            laps=row.laps,
            sets=row.sets,
            splits=row.splits,
            structure=row.structure,
            series=row.series,
            error=row.error,
            parsed_at=row.parsed_at,
        )
