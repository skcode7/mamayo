from __future__ import annotations

from datetime import UTC, date, datetime

from app.models import Activity, ScheduledWorkout, UserProfile
from app.plans.matching import (
    activity_local_date,
    canonical_sport_type,
    find_compatible_activity,
    find_compatible_workout,
    planned_sport_codes,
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


def workout(
    session,
    *,
    day: date,
    sport_type: int = 1,
    structure=None,
    name="P1",
    origin="coros",
    activity_id=None,
    activity_link_mode=None,
):
    row = ScheduledWorkout(
        external_key=f"standalone:{name}:{day.isoformat()}",
        date=day,
        name=name,
        sport_type=sport_type,
        origin=origin,
        activity_id=activity_id,
        activity_link_mode=activity_link_mode,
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
    assert planned_sport_type(4) == 4
    assert planned_sport_type(402) == 4
    assert planned_sport_type(400) == 400
    assert planned_sport_type(999) is None


def test_canonical_sport_mapping_accepts_plan_and_activity_codes() -> None:
    assert canonical_sport_type(1) == 1
    assert canonical_sport_type(100) == 1
    assert canonical_sport_type(105) == 1
    assert canonical_sport_type(999) is None
    assert planned_sport_codes(100) == (1, 100, 102, 103, 104, 105)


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


def test_running_alias_on_planned_session_matches_activity(session) -> None:
    day = date(2026, 12, 5)
    expected = workout(session, day=day, sport_type=100)
    row = activity(
        session,
        sport_type=100,
        started_at=datetime(2026, 12, 5, 15, 0, tzinfo=UTC),
    )

    assert find_compatible_workout(session, row).id == expected.id
    assert find_compatible_activity(session, expected).id == row.id


def test_automatic_match_uses_profile_local_date(session) -> None:
    session.add(UserProfile(nickname="karlos", timezone="America/Guayaquil"))
    session.commit()
    expected = workout(session, day=date(2026, 12, 5), sport_type=1)
    row = activity(session, started_at=datetime(2026, 12, 6, 2, 0, tzinfo=UTC))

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


def test_workout_without_structure_is_matched_for_session(session) -> None:
    day = date(2026, 12, 5)
    expected = workout(
        session, day=day, sport_type=1, structure={}, origin="app"
    )
    row = activity(session, started_at=datetime(2026, 12, 5, 15, 0, tzinfo=UTC))

    assert find_compatible_workout(session, row).id == expected.id


def test_automatic_match_requires_one_activity_and_one_workout(session) -> None:
    day = date(2026, 12, 5)
    workout(session, day=day, sport_type=1)
    first = activity(session, started_at=datetime(2026, 12, 5, 15, 0, tzinfo=UTC))
    second = activity(session, started_at=datetime(2026, 12, 5, 16, 0, tzinfo=UTC))

    assert find_compatible_workout(session, first) is None
    assert find_compatible_workout(session, second) is None


def test_manual_link_wins_on_a_different_date(session) -> None:
    row = activity(session, started_at=datetime(2026, 12, 5, 15, 0, tzinfo=UTC))
    expected = workout(
        session,
        day=date(2026, 12, 7),
        sport_type=1,
        structure={},
        activity_id=row.id,
        activity_link_mode="manual",
    )

    assert find_compatible_workout(session, row).id == expected.id


def test_ignored_workout_is_not_automatically_relinked(session) -> None:
    day = date(2026, 12, 5)
    workout(
        session,
        day=day,
        sport_type=1,
        structure={},
        activity_link_mode="ignored",
    )
    row = activity(session, started_at=datetime(2026, 12, 5, 15, 0, tzinfo=UTC))

    assert find_compatible_workout(session, row) is None


def test_unsupported_activity_sport_returns_none(session) -> None:
    workout(session, day=date(2026, 12, 5), sport_type=1)
    row = activity(
        session, sport_type=999,
        started_at=datetime(2026, 12, 5, 15, 0, tzinfo=UTC),
    )

    assert find_compatible_workout(session, row) is None
