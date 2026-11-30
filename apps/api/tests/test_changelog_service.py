from __future__ import annotations

from app.changelog.fetcher import FetchResult
from app.changelog.repository import ChangelogRepository
from app.changelog.service import ChangelogService
from app.models import SourceWatch


class StubFetcher:
    def __init__(self, results: list[FetchResult]) -> None:
        self.results = list(results)
        self.calls: list[tuple[str, str | None, str | None]] = []
        self.closed = False

    def fetch(
        self,
        url: str,
        *,
        etag: str | None = None,
        last_modified: str | None = None,
    ) -> FetchResult:
        self.calls.append((url, etag, last_modified))
        return self.results.pop(0)

    def close(self) -> None:
        self.closed = True


def make_watch(
    session,
    name: str = "coros-mcp-changelog",
    url: str = "https://example.com/CHANGELOG.md",
    enabled: bool = True,
) -> SourceWatch:
    watch = SourceWatch(
        name=name,
        url=url,
        source_type="changelog",
        enabled=enabled,
    )
    session.add(watch)
    session.commit()
    session.refresh(watch)
    return watch


def test_first_check_creates_event_then_unchanged(session) -> None:
    watch = make_watch(session)
    fetcher = StubFetcher(
        [
            FetchResult(content="uno\ndos\n", status_code=200, etag='"v1"'),
            FetchResult(content="uno\ndos\n", status_code=200, etag='"v1"'),
        ]
    )
    service = ChangelogService(session, fetcher=fetcher)

    first = service.check()
    assert first.checked == 1
    assert first.changed == 1
    assert first.errors == 0
    assert first.sources[0].event_id is not None

    second = service.check()
    assert second.unchanged == 1
    assert second.changed == 0
    assert fetcher.calls[1][1] == '"v1"'

    _, total = ChangelogRepository(session).list_events(limit=10, offset=0)
    assert total == 1
    assert watch.last_error is None


def test_change_creates_event_with_previous_hash(session) -> None:
    make_watch(session)
    fetcher = StubFetcher(
        [
            FetchResult(content="uno\n", status_code=200),
            FetchResult(content="uno\ndos\n", status_code=200),
        ]
    )
    service = ChangelogService(session, fetcher=fetcher)
    service.check()
    summary = service.check()

    assert summary.changed == 1
    events, total = ChangelogRepository(session).list_events(limit=10, offset=0)
    assert total == 2
    assert events[0].previous_hash == events[1].new_hash
    assert "dos" in events[0].summary


def test_error_does_not_stop_next_source(session) -> None:
    first = make_watch(session, name="primaria")
    make_watch(session, name="secundaria", url="https://example.com/otro.md")
    fetcher = StubFetcher(
        [
            FetchResult(status_code=503, error="HTTP 503"),
            FetchResult(content="contenido nuevo", status_code=200),
        ]
    )
    service = ChangelogService(session, fetcher=fetcher)

    summary = service.check()
    assert summary.checked == 2
    assert summary.errors == 1
    assert summary.changed == 1
    assert summary.sources[0].status == "error"
    assert summary.sources[1].status == "changed"
    assert first.last_error == "HTTP 503"

    _, total = ChangelogRepository(session).list_events(limit=10, offset=0)
    assert total == 1


def test_not_modified_updates_check_without_event(session) -> None:
    watch = make_watch(session)
    fetcher = StubFetcher(
        [
            FetchResult(content="uno\n", status_code=200, etag='"v1"'),
            FetchResult(status_code=304, not_modified=True, etag='"v2"'),
        ]
    )
    service = ChangelogService(session, fetcher=fetcher)
    service.check()
    summary = service.check()

    assert summary.not_modified == 1
    assert watch.etag == '"v2"'
    _, total = ChangelogRepository(session).list_events(limit=10, offset=0)
    assert total == 1


def test_disabled_source_is_skipped(session) -> None:
    make_watch(session, name="primaria")
    make_watch(session, name="secundaria", enabled=False)
    fetcher = StubFetcher([FetchResult(content="uno\n", status_code=200)])
    service = ChangelogService(session, fetcher=fetcher)

    summary = service.check()
    assert summary.total == 1
    assert summary.checked == 1
    assert len(fetcher.calls) == 1


def test_names_filter_checks_only_requested_source(session) -> None:
    make_watch(session, name="primaria")
    make_watch(session, name="secundaria", url="https://example.com/otro.md")
    fetcher = StubFetcher([FetchResult(content="uno\n", status_code=200)])
    service = ChangelogService(session, fetcher=fetcher)

    summary = service.check(names=["secundaria"])
    assert summary.total == 1
    assert fetcher.calls[0][0] == "https://example.com/otro.md"


def test_empty_content_records_error(session) -> None:
    watch = make_watch(session)
    fetcher = StubFetcher([FetchResult(content="   \n", status_code=200)])
    summary = ChangelogService(session, fetcher=fetcher).check()

    assert summary.errors == 1
    assert watch.last_error == "La fuente devolvió contenido vacío."
    _, total = ChangelogRepository(session).list_events(limit=10, offset=0)
    assert total == 0
