from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from ..models import ChangelogEvent, SourceWatch


class SourceWatchRead(BaseModel):
    id: int
    name: str
    url: str
    source_type: str
    enabled: bool
    content_hash: str | None
    last_checked_at: datetime | None
    last_changed_at: datetime | None
    last_error: str | None
    has_snapshot: bool

    @classmethod
    def from_row(cls, row: SourceWatch) -> SourceWatchRead:
        return cls(
            id=row.id,
            name=row.name,
            url=row.url,
            source_type=row.source_type,
            enabled=row.enabled,
            content_hash=row.content_hash,
            last_checked_at=row.last_checked_at,
            last_changed_at=row.last_changed_at,
            last_error=row.last_error,
            has_snapshot=row.content_hash is not None,
        )


class SourceWatchList(BaseModel):
    items: list[SourceWatchRead]
    total: int


class ChangelogEventRead(BaseModel):
    id: int
    watch_id: int
    source: str
    created_at: datetime
    previous_hash: str | None
    new_hash: str
    summary: str

    @classmethod
    def from_row(cls, row: ChangelogEvent) -> ChangelogEventRead:
        return cls(
            id=row.id,
            watch_id=row.watch_id,
            source=row.watch.name,
            created_at=row.created_at,
            previous_hash=row.previous_hash,
            new_hash=row.new_hash,
            summary=row.summary,
        )


class ChangelogEventList(BaseModel):
    items: list[ChangelogEventRead]
    total: int
    limit: int
    offset: int


class SourceCheckRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    source: str
    status: str
    event_id: int | None
    error: str | None


class CheckSummaryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    total: int
    checked: int
    changed: int
    unchanged: int
    not_modified: int
    errors: int
    sources: list[SourceCheckRead]
