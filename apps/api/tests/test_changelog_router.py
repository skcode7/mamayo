from __future__ import annotations

from app.changelog.deps import get_changelog_service
from app.changelog.fetcher import FetchResult
from app.changelog.service import ChangelogService
from app.models import SourceWatch


class StubFetcher:
    def __init__(self, results: list[FetchResult]) -> None:
        self.results = list(results)

    def fetch(self, url: str, *, etag=None, last_modified=None) -> FetchResult:
        return self.results.pop(0)

    def close(self) -> None:
        pass


def seed_watch(session) -> SourceWatch:
    watch = SourceWatch(
        name="coros-mcp-changelog",
        url="https://example.com/CHANGELOG.md",
        source_type="changelog",
        enabled=True,
    )
    session.add(watch)
    session.commit()
    session.refresh(watch)
    return watch


def test_check_events_and_status(app, client, session) -> None:
    seed_watch(session)
    fetcher = StubFetcher(
        [
            FetchResult(content="uno\ndos\n", status_code=200),
            FetchResult(content="uno\ndos\n", status_code=200),
        ]
    )
    service = ChangelogService(session, fetcher=fetcher)
    app.dependency_overrides[get_changelog_service] = lambda: service
    try:
        first = client.post("/integrations/coros/changelog/check")
        assert first.status_code == 200
        body = first.json()
        assert body["changed"] == 1
        assert body["errors"] == 0
        assert body["sources"][0]["source"] == "coros-mcp-changelog"
        assert body["sources"][0]["event_id"] is not None

        second = client.post("/integrations/coros/changelog/check")
        assert second.status_code == 200
        assert second.json()["unchanged"] == 1
    finally:
        app.dependency_overrides.clear()

    events = client.get("/integrations/coros/changelog/events?limit=10")
    assert events.status_code == 200
    body = events.json()
    assert body["total"] == 1
    assert body["items"][0]["source"] == "coros-mcp-changelog"
    assert body["items"][0]["summary"]
    assert "content_snapshot" not in body["items"][0]

    status = client.get("/integrations/coros/changelog/status")
    assert status.status_code == 200
    body = status.json()
    assert body["total"] == 1
    item = body["items"][0]
    assert item["has_snapshot"] is True
    assert item["last_checked_at"] is not None
    assert item["last_error"] is None
    assert "content_snapshot" not in item
    assert "summary" not in item


def test_status_reports_last_error(app, client, session) -> None:
    seed_watch(session)
    fetcher = StubFetcher([FetchResult(status_code=500, error="HTTP 500")])
    service = ChangelogService(session, fetcher=fetcher)
    app.dependency_overrides[get_changelog_service] = lambda: service
    try:
        response = client.post("/integrations/coros/changelog/check")
        assert response.status_code == 200
        assert response.json()["errors"] == 1

        events = client.get("/integrations/coros/changelog/events")
        assert events.json()["total"] == 0
    finally:
        app.dependency_overrides.clear()

    status = client.get("/integrations/coros/changelog/status").json()
    assert status["items"][0]["last_error"] == "HTTP 500"
    assert status["items"][0]["last_checked_at"] is not None
