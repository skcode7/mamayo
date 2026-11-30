from __future__ import annotations

from datetime import date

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
