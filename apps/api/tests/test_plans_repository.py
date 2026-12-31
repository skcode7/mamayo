from __future__ import annotations

from dataclasses import replace
from datetime import date

import pytest
from sqlalchemy.exc import IntegrityError

from app.models import Activity, ScheduledWorkout
from app.plans.base import PlanCourse, PlanDetail, PlanRecord, ScheduleRecord
from app.plans.repository import PlanRepository, ScheduleRepository


def plan(external_id: str = "plan-1") -> PlanRecord:
    return PlanRecord(
        external_id=external_id,
        name="P10017",
        status="In progress",
        plan_type="custom",
        record_role="execution",
        editable=False,
        overview="P10085",
        start_date=date(2026, 11, 23),
        end_date=date(2027, 1, 22),
        weeks=8,
        frequency=3.0,
    )


def session_record() -> ScheduleRecord:
    return ScheduleRecord(
        date=date(2026, 11, 23),
        name="P10573",
        plan_external_id="plan-1",
        id_in_plan=1,
        estimated_seconds=2694,
    )


def test_plan_upsert_and_detail(session) -> None:
    repo = PlanRepository(session)
    row, created = repo.upsert(plan(), raw_payload_id=None)
    assert created is True
    assert row.external_id == "plan-1"

    again, created_again = repo.upsert(plan(), raw_payload_id=None)
    assert created_again is False
    assert again.id == row.id

    detail = PlanDetail(
        external_id="plan-1",
        name="P10017",
        status="In progress",
        plan_type="custom",
        overview="P10085",
        start_date=date(2026, 11, 23),
        end_date=date(2027, 1, 22),
        weeks=8,
        editable=False,
        score=79.0,
        days_count=2,
        workouts_count=1,
        rest_days=1,
        courses=[],
    )
    updated = repo.apply_detail(detail, raw_payload_id=None)
    assert updated.score == 79.0
    assert updated.workouts_count == 1


def test_schedule_key_and_course_update(session) -> None:
    repo = ScheduleRepository(session)
    row, created = repo.upsert(session_record(), raw_payload_id=None)
    assert created is True
    assert row.external_key == "plan:plan-1:1"

    again, created_again = repo.upsert(session_record(), raw_payload_id=None)
    assert created_again is False
    assert again.id == row.id

    updated = repo.apply_course(
        "plan-1",
        PlanCourse(
            date=date(2026, 11, 23),
            day_no=0,
            name="P10573",
            sport_type=4,
            status="Completed",
            score=71.0,
        ),
    )
    assert updated is True
    assert repo.list(limit=10, offset=0)[0][0].sport_type == 4


def test_schedule_sport_filter_matches_canonical_and_alias_codes(session) -> None:
    repo = ScheduleRepository(session)
    repo.upsert(replace(session_record(), sport_type=100), raw_payload_id=None)

    canonical_rows, canonical_total = repo.list(
        limit=10, offset=0, sport_type=1
    )
    alias_rows, alias_total = repo.list(limit=10, offset=0, sport_type=100)

    assert canonical_total == alias_total == 1
    assert canonical_rows[0].sport_type == alias_rows[0].sport_type == 100


def test_schedule_upsert_stores_sport_and_structure_without_clearing(session) -> None:
    repo = ScheduleRepository(session)
    structure = {"sportType": 1, "sections": [{"sectionType": 1}]}
    detailed = replace(
        session_record(),
        sport_type=1,
        structure=structure,
    )

    row, created = repo.upsert(detailed, raw_payload_id=None)
    assert created is True
    assert row.sport_type == 1
    assert row.structure == structure

    again, created_again = repo.upsert(session_record(), raw_payload_id=None)
    assert created_again is False
    assert again.sport_type == 1
    assert again.structure == structure


def test_schedule_upsert_preserves_manual_and_ignored_activity_links(session) -> None:
    repo = ScheduleRepository(session)
    row, _ = repo.upsert(session_record(), raw_payload_id=None)
    activity = Activity(
        external_id="activity-1",
        sport_type=100,
        sport_name="Outdoor Run",
    )
    session.add(activity)
    session.commit()

    row.activity_id = activity.id
    row.activity_link_mode = "manual"
    session.commit()

    moved = replace(session_record(), date=date(2026, 11, 24))
    updated, created = repo.upsert(moved, raw_payload_id=None)

    assert created is False
    assert updated.id == row.id
    assert updated.date == date(2026, 11, 24)
    assert updated.activity_id == activity.id
    assert updated.activity_link_mode == "manual"

    updated.activity_id = None
    updated.activity_link_mode = "ignored"
    session.commit()
    repo.upsert(replace(moved, date=date(2026, 11, 25)), raw_payload_id=None)

    assert updated.activity_id is None
    assert updated.activity_link_mode == "ignored"


def test_schedule_activity_link_is_unique(session) -> None:
    first = ScheduledWorkout(
        external_key="standalone:1",
        date=date(2026, 11, 23),
        name="Session 1",
    )
    second = ScheduledWorkout(
        external_key="standalone:2",
        date=date(2026, 11, 24),
        name="Session 2",
    )
    activity = Activity(
        external_id="activity-1",
        sport_type=100,
        sport_name="Outdoor Run",
    )
    session.add_all([first, second, activity])
    session.commit()

    first.activity_id = activity.id
    first.activity_link_mode = "manual"
    session.commit()

    second.activity_id = activity.id
    second.activity_link_mode = "manual"
    session.add(second)
    with pytest.raises(IntegrityError):
        session.commit()


def test_apply_course_stores_structure(session) -> None:
    repo = ScheduleRepository(session)
    repo.upsert(session_record(), raw_payload_id=None)
    assert repo.list(limit=10, offset=0)[0][0].structure is None

    phases = {"dayNo": 0, "courseName": "P10573", "phases": [{"type": "warmup"}]}
    course = PlanCourse(
        date=date(2026, 11, 23),
        day_no=0,
        name="P10573",
        sport_type=1,
        status=None,
        score=None,
        structure=phases,
    )
    assert repo.apply_course("plan-1", course) is True
    assert repo.list(limit=10, offset=0)[0][0].structure == phases

    resynced = PlanCourse(
        date=date(2026, 11, 23),
        day_no=0,
        name="P10573",
        sport_type=1,
        status="Completed",
        score=71.0,
        structure=None,
    )
    assert repo.apply_course("plan-1", resynced) is True
    row = repo.list(limit=10, offset=0)[0][0]
    assert row.structure == phases
    assert row.status == "Completed"
