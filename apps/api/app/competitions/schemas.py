from __future__ import annotations

from datetime import date as DateType

from pydantic import BaseModel, Field

from ..models import Competition


class CompetitionCreate(BaseModel):
    date: DateType
    name: str = Field(min_length=1, max_length=255)
    discipline: str | None = "running"
    distance_meters: int | None = Field(default=None, ge=0)
    official_time_seconds: int | None = Field(default=None, ge=0)
    pace_seconds_per_km: int | None = Field(default=None, ge=0)
    overall_position: int | None = Field(default=None, ge=1)
    category_position: int | None = Field(default=None, ge=1)
    category: str | None = None
    location: str | None = None
    event_url: str | None = None
    notes: str | None = None


class CompetitionUpdate(BaseModel):
    date: DateType | None = None
    name: str | None = Field(default=None, min_length=1, max_length=255)
    discipline: str | None = None
    distance_meters: int | None = Field(default=None, ge=0)
    official_time_seconds: int | None = Field(default=None, ge=0)
    pace_seconds_per_km: int | None = Field(default=None, ge=0)
    overall_position: int | None = Field(default=None, ge=1)
    category_position: int | None = Field(default=None, ge=1)
    category: str | None = None
    location: str | None = None
    event_url: str | None = None
    notes: str | None = None


class CompetitionRead(BaseModel):
    id: int
    date: DateType
    name: str
    discipline: str | None
    distance_meters: int | None
    official_time_seconds: int | None
    pace_seconds_per_km: int | None
    overall_position: int | None
    category_position: int | None
    category: str | None
    location: str | None
    event_url: str | None
    notes: str | None
    activity_id: int | None
    source: str

    @classmethod
    def from_row(cls, row: Competition) -> CompetitionRead:
        return cls(**{field: getattr(row, field) for field in cls.model_fields})


class CompetitionList(BaseModel):
    items: list[CompetitionRead]
    total: int
    limit: int
    offset: int


class ImportErrorRead(BaseModel):
    line: int
    message: str


class ImportResult(BaseModel):
    created: int
    updated: int
    skipped: int
    errors: list[ImportErrorRead]


class LinkRequest(BaseModel):
    activity_id: int
