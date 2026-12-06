from __future__ import annotations

from datetime import UTC, date, datetime

from app.models import Activity, ScheduledWorkout, UserProfile
from app.plans.matching import (
    activity_local_date,
    find_compatible_workout,
    planned_sport_type,
)


def activity(session, *, sport_type: int = 100, started_at=None) -> Activity:
    row = Activity(
        external_id=f"act-{sport_type}-{started_at or 'none'}",
        sport_type=sport_type,
        sport_name="Outdoor Run" if sport_type != 200 else "Cycling",
        started_at=started_at,
    )
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


def workout(session, *, day: date, sport_type: int = 1, structure=None, name="P1"):
    row = ScheduledWorkout(
        external_key=f"standalone:{name}:{day.isoformat()}",
        date=day,
        name=name,
        sport_type=sport_type,
        structure=(
            structure
            if structure is not None
            else {"sections": [{"sectionType": 1}]}
        ),
    )
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


def test_planned_sport_mapping() -> None:
    assert planned_sport_type(100) == 1
    assert planned_sport_type(101) == 5
    assert planned_sport_type(200) == 2
    assert planned_sport_type(203) == 2
    assert planned_sport_type(400) is None


def test_local_date_uses_profile_timezone(session) -> None:
    session.add(UserProfile(nickname="karlos", timezone="America/Guayaquil"))
    session.commit()
    # 2026-12-06 02:00 UTC es 2026-12-05 21:00 en Guayaquil.
    row = activity(
        session, started_at=datetime(2026, 12, 6, 2, 0, tzinfo=UTC)
    )

    assert activity_local_date(session, row) == date(2026, 12, 5)


def test_finds_single_compatible_workout(session) -> None:
    day = date(2026, 12, 5)
    expected = workout(session, day=day, sport_type=1)
    row = activity(session, started_at=datetime(2026, 12, 5, 15, 0, tzinfo=UTC))

    assert find_compatible_workout(session, row).id == expected.id


def test_ambiguous_or_wrong_sport_returns_none(session) -> None:
    day = date(2026, 12, 5)
    workout(session, day=day, sport_type=1, name="A")
    workout(session, day=day, sport_type=1, name="B")
    row = activity(session, started_at=datetime(2026, 12, 5, 15, 0, tzinfo=UTC))

    assert find_compatible_workout(session, row) is None

    other = activity(
        session,
        sport_type=200,
        started_at=datetime(2026, 12, 5, 16, 0, tzinfo=UTC),
    )
    assert find_compatible_workout(session, other) is None


def test_workout_without_structure_is_not_used(session) -> None:
    day = date(2026, 12, 5)
    workout(session, day=day, sport_type=1, structure={})
    row = activity(session, started_at=datetime(2026, 12, 5, 15, 0, tzinfo=UTC))

    assert find_compatible_workout(session, row) is None


def test_unsupported_activity_sport_returns_none(session) -> None:
    workout(session, day=date(2026, 12, 5), sport_type=1)
    row = activity(
        session,
        sport_type=400,
        started_at=datetime(2026, 12, 5, 15, 0, tzinfo=UTC),
    )

    assert find_compatible_workout(session, row) is None
