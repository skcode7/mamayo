from __future__ import annotations

from datetime import UTC, date, datetime

from app.competitions.parser import CompetitionInput, normalize_name
from app.competitions.repository import CompetitionRepository
from app.sports.base import ActivityRecord
from app.sports.repository import ActivityRepository, RawPayloadRepository


def competition(name: str = "Media Maratón") -> CompetitionInput:
    return CompetitionInput(
        date=date(2024, 5, 5),
        name=name,
        normalized_name=normalize_name(name),
        discipline="running",
        distance_meters=21098,
        official_time_seconds=5720,
        pace_seconds_per_km=271,
        overall_position=120,
        category_position=15,
        category="M40",
        location="Quito",
        event_url=None,
        notes=None,
    )


def test_upsert_deduplicates(session) -> None:
    repo = CompetitionRepository(session)
    first, created = repo.upsert(competition(), source="manual")
    second, created_again = repo.upsert(competition(), source="csv")

    assert created is True
    assert created_again is False
    assert second.id == first.id
    assert second.source == "csv"


def test_list_filters(session) -> None:
    repo = CompetitionRepository(session)
    repo.upsert(competition(), source="manual")
    repo.upsert(competition("Otra Carrera"), source="manual")

    rows, total = repo.list(limit=10, offset=0, discipline="running")
    assert total == 2

    rows, total = repo.list(
        limit=10, offset=0, from_date=date(2024, 1, 1), to_date=date(2024, 12, 31)
    )
    assert total == 2

    rows, total = repo.list(limit=10, offset=0, distance_meters=999)
    assert total == 0


def test_link_activity(session) -> None:
    raw = RawPayloadRepository(session).create(
        tool_name="querySportRecords", scope="activities", payload={}, sync_run_id=None
    )
    start = datetime(2024, 5, 5, 7, 0, tzinfo=UTC)
    activity, _ = ActivityRepository(session).upsert(
        ActivityRecord(
            external_id="a-1",
            sport_type=100,
            sport_name="Outdoor Run",
            location="Quito",
            started_at=start,
            ended_at=start,
            duration_seconds=5720,
            distance_meters=21098,
            avg_pace_seconds_per_km=271,
            avg_hr=150,
            calories=1200,
            sets=None,
        ),
        raw_payload_id=raw.id,
    )
    repo = CompetitionRepository(session)
    row, _ = repo.upsert(competition(), source="manual")

    linked = repo.link_activity(row.id, activity.id)
    assert linked.activity_id == activity.id

    unlinked = repo.unlink_activity(row.id)
    assert unlinked.activity_id is None
