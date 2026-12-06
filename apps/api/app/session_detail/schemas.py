from __future__ import annotations

from typing import Any

from pydantic import BaseModel


class SessionSegmentRead(BaseModel):
    key: str
    kind: str
    label: str
    source: str
    target: dict[str, Any] | None = None
    measured: dict[str, Any] | None = None
    feedback: str | None = None


class HeartRateSummaryRead(BaseModel):
    samples: int
    avg: float | None
    min: int | float | None
    max: int | float | None
    minutes: int
    start: str | None
    end: str | None


class HeartRateZoneRead(BaseModel):
    zone: int
    label: str
    min_bpm: int
    max_bpm: int
    seconds: int
    percent: float


class HeartRateBucketRead(BaseModel):
    at: str
    samples: int
    avg: float
    min: int | float
    max: int | float


class HeartRateDetailRead(BaseModel):
    summary: HeartRateSummaryRead
    zones: list[HeartRateZoneRead] | None
    buckets: list[HeartRateBucketRead]


class SessionDetailRead(BaseModel):
    activity_id: int
    sport: str
    source: str
    segments: list[SessionSegmentRead]
    heart_rate: HeartRateDetailRead | None
