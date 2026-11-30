from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field

from sqlalchemy.orm import Session

from ..models import SourceWatch
from ..time import utcnow
from .content import build_summary, hash_content, normalize_content
from .fetcher import ChangelogFetcher
from .repository import ChangelogRepository


@dataclass(frozen=True)
class SourceCheck:
    source: str
    status: str
    event_id: int | None = None
    error: str | None = None


@dataclass(frozen=True)
class CheckSummary:
    total: int
    checked: int
    changed: int
    unchanged: int
    not_modified: int
    errors: int
    sources: list[SourceCheck] = field(default_factory=list)


class ChangelogService:
    def __init__(
        self,
        session: Session,
        fetcher: ChangelogFetcher | None = None,
    ) -> None:
        self.session = session
        self.repository = ChangelogRepository(session)
        self._owns_fetcher = fetcher is None
        self.fetcher = fetcher or ChangelogFetcher()

    def close(self) -> None:
        if self._owns_fetcher:
            self.fetcher.close()

    def check(self, names: Sequence[str] | None = None) -> CheckSummary:
        watches = self.repository.list_watches(enabled_only=True, names=names)
        results = [self._check_watch(watch) for watch in watches]
        return CheckSummary(
            total=len(watches),
            checked=len(results),
            changed=sum(1 for result in results if result.status == "changed"),
            unchanged=sum(1 for result in results if result.status == "unchanged"),
            not_modified=sum(
                1 for result in results if result.status == "not_modified"
            ),
            errors=sum(1 for result in results if result.status == "error"),
            sources=results,
        )

    def _check_watch(self, watch: SourceWatch) -> SourceCheck:
        checked_at = utcnow()
        fetched = self.fetcher.fetch(
            watch.url,
            etag=watch.etag,
            last_modified=watch.last_modified,
        )

        if fetched.error:
            self.repository.record_check(
                watch, checked_at=checked_at, error=fetched.error
            )
            return SourceCheck(
                source=watch.name, status="error", error=fetched.error
            )

        if fetched.not_modified:
            self.repository.record_check(
                watch,
                checked_at=checked_at,
                etag=fetched.etag,
                last_modified=fetched.last_modified,
            )
            return SourceCheck(source=watch.name, status="not_modified")

        content = normalize_content(fetched.content or "")
        if not content.strip():
            error = "La fuente devolvió contenido vacío."
            self.repository.record_check(watch, checked_at=checked_at, error=error)
            return SourceCheck(source=watch.name, status="error", error=error)

        digest = hash_content(content)
        if digest == watch.content_hash:
            self.repository.record_check(
                watch,
                checked_at=checked_at,
                etag=fetched.etag,
                last_modified=fetched.last_modified,
            )
            return SourceCheck(source=watch.name, status="unchanged")

        summary = build_summary(watch.content_snapshot, content)
        event = self.repository.record_change(
            watch,
            content=content,
            content_hash=digest,
            summary=summary,
            checked_at=checked_at,
            changed_at=checked_at,
            etag=fetched.etag,
            last_modified=fetched.last_modified,
        )
        return SourceCheck(
            source=watch.name, status="changed", event_id=event.id
        )
