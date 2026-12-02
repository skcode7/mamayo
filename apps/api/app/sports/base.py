from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Protocol


@dataclass(frozen=True)
class ActivityRecord:
    external_id: str
    sport_type: int
    sport_name: str
    location: str | None
    started_at: datetime
    ended_at: datetime | None
    duration_seconds: int | None
    distance_meters: int | None
    avg_pace_seconds_per_km: int | None
    avg_hr: int | None
    calories: int | None
    sets: int | None


@dataclass(frozen=True)
class FitTarget:
    external_id: str
    sport_type: int


@dataclass(frozen=True)
class ActivityBatch:
    records: list[ActivityRecord]
    skipped: int
    raw: dict


class SportsDataSource(Protocol):
    async def fetch_activities(
        self, start_date: date, end_date: date
    ) -> ActivityBatch: ...

    async def fetch_fit_urls(
        self, targets: list[FitTarget]
    ) -> dict[FitTarget, str]: ...

    async def fetch_activity_detail(self, target: FitTarget) -> str: ...
