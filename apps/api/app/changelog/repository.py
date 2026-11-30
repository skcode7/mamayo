from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from ..models import ChangelogEvent, SourceWatch


class ChangelogRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_watches(
        self, *, enabled_only: bool = False, names: Sequence[str] | None = None
    ) -> list[SourceWatch]:
        statement = select(SourceWatch).order_by(SourceWatch.id)
        if enabled_only:
            statement = statement.where(SourceWatch.enabled.is_(True))
        if names:
            statement = statement.where(SourceWatch.name.in_(list(names)))
        return list(self.session.scalars(statement).all())

    def get_watch(self, name: str) -> SourceWatch | None:
        return self.session.scalar(select(SourceWatch).where(SourceWatch.name == name))

    def record_check(
        self,
        watch: SourceWatch,
        *,
        checked_at: datetime,
        etag: str | None = None,
        last_modified: str | None = None,
        error: str | None = None,
    ) -> SourceWatch:
        watch.last_checked_at = checked_at
        watch.updated_at = checked_at
        if error is None:
            watch.last_error = None
        else:
            watch.last_error = error[:2000]
        if etag:
            watch.etag = etag
        if last_modified:
            watch.last_modified = last_modified
        self.session.commit()
        self.session.refresh(watch)
        return watch

    def record_change(
        self,
        watch: SourceWatch,
        *,
        content: str,
        content_hash: str,
        summary: str,
        checked_at: datetime,
        changed_at: datetime,
        etag: str | None = None,
        last_modified: str | None = None,
    ) -> ChangelogEvent:
        event = ChangelogEvent(
            watch=watch,
            previous_hash=watch.content_hash,
            new_hash=content_hash,
            summary=summary,
            created_at=changed_at,
        )
        watch.content_hash = content_hash
        watch.content_snapshot = content
        watch.last_changed_at = changed_at
        watch.last_checked_at = checked_at
        watch.last_error = None
        watch.updated_at = checked_at
        if etag:
            watch.etag = etag
        if last_modified:
            watch.last_modified = last_modified
        self.session.add(event)
        self.session.commit()
        self.session.refresh(event)
        self.session.refresh(watch)
        return event

    def list_events(
        self, *, limit: int, offset: int
    ) -> tuple[list[ChangelogEvent], int]:
        total = self.session.scalar(select(func.count()).select_from(ChangelogEvent))
        rows = self.session.scalars(
            select(ChangelogEvent)
            .options(joinedload(ChangelogEvent.watch))
            .order_by(ChangelogEvent.created_at.desc(), ChangelogEvent.id.desc())
            .limit(limit)
            .offset(offset)
        ).all()
        return list(rows), int(total or 0)
