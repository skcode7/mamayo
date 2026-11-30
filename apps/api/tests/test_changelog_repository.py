from __future__ import annotations

from datetime import timedelta

from app.changelog.content import hash_content
from app.changelog.repository import ChangelogRepository
from app.models import SourceWatch
from app.time import as_utc, utcnow


def make_watch(
    session, name: str = "coros-mcp-changelog", enabled: bool = True
) -> SourceWatch:
    watch = SourceWatch(
        name=name,
        url="https://example.com/CHANGELOG.md",
        source_type="changelog",
        enabled=enabled,
    )
    session.add(watch)
    session.commit()
    session.refresh(watch)
    return watch


def test_record_check_updates_state_and_clears_error(session) -> None:
    repo = ChangelogRepository(session)
    watch = make_watch(session)
    first = utcnow()

    repo.record_check(
        watch, checked_at=first, etag='"v1"', last_modified="Mon, 30 Nov 2026"
    )
    assert as_utc(watch.last_checked_at) == first
    assert watch.etag == '"v1"'
    assert watch.last_modified == "Mon, 30 Nov 2026"
    assert watch.last_error is None

    repo.record_check(watch, checked_at=first + timedelta(hours=1), error="HTTP 500")
    assert watch.last_error == "HTTP 500"
    assert watch.etag == '"v1"'

    repo.record_check(watch, checked_at=first + timedelta(hours=2))
    assert watch.last_error is None


def test_record_change_creates_events_with_previous_hash(session) -> None:
    repo = ChangelogRepository(session)
    watch = make_watch(session)
    now = utcnow()
    first_content = "linea uno\n"
    first_hash = hash_content(first_content)

    first = repo.record_change(
        watch,
        content=first_content,
        content_hash=first_hash,
        summary="Primera captura",
        checked_at=now,
        changed_at=now,
    )
    assert first.previous_hash is None
    assert first.new_hash == first_hash
    assert watch.content_hash == first_hash
    assert watch.content_snapshot == first_content
    assert as_utc(watch.last_changed_at) == now

    second_content = "linea uno\nlinea dos\n"
    second_hash = hash_content(second_content)
    second = repo.record_change(
        watch,
        content=second_content,
        content_hash=second_hash,
        summary="+linea dos",
        checked_at=now + timedelta(days=1),
        changed_at=now + timedelta(days=1),
    )
    assert second.previous_hash == first_hash
    assert second.new_hash == second_hash

    events, total = repo.list_events(limit=10, offset=0)
    assert total == 2
    assert [event.new_hash for event in events] == [second_hash, first_hash]

    page, page_total = repo.list_events(limit=1, offset=1)
    assert page_total == 2
    assert page[0].new_hash == first_hash


def test_list_watches_filters_by_enabled_and_name(session) -> None:
    repo = ChangelogRepository(session)
    make_watch(session, "primaria")
    make_watch(session, "secundaria", enabled=False)

    assert len(repo.list_watches()) == 2
    assert [watch.name for watch in repo.list_watches(enabled_only=True)] == [
        "primaria"
    ]
    assert [watch.name for watch in repo.list_watches(names=["secundaria"])] == [
        "secundaria"
    ]
