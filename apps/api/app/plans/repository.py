from __future__ import annotations

from datetime import date

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from ..models import ScheduledWorkout, TrainingPlan
from ..time import utcnow
from .base import PlanCourse, PlanDetail, PlanRecord, ScheduleRecord
from .matching import planned_sport_codes


class PlanRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def upsert(self, record: PlanRecord, *, raw_payload_id: int | None) -> tuple[TrainingPlan, bool]:
        row = self.session.scalar(
            select(TrainingPlan).where(TrainingPlan.external_id == record.external_id)
        )
        created = row is None
        if row is None:
            row = TrainingPlan(external_id=record.external_id, name=record.name)
            self.session.add(row)
        row.name = record.name
        row.status = record.status
        row.plan_type = record.plan_type
        row.record_role = record.record_role
        row.editable = record.editable
        row.overview = record.overview
        row.start_date = record.start_date
        row.end_date = record.end_date
        row.weeks = record.weeks
        row.frequency = record.frequency
        if raw_payload_id is not None:
            row.raw_payload_id = raw_payload_id
        row.updated_at = utcnow()
        self.session.commit()
        self.session.refresh(row)
        return row, created

    def apply_detail(self, detail: PlanDetail, *, raw_payload_id: int | None) -> TrainingPlan | None:
        row = self.session.scalar(
            select(TrainingPlan).where(TrainingPlan.external_id == detail.external_id)
        )
        if row is None:
            return None
        row.score = detail.score
        row.days_count = detail.days_count
        row.workouts_count = detail.workouts_count
        row.rest_days = detail.rest_days
        if detail.start_date:
            row.start_date = detail.start_date
        if detail.end_date:
            row.end_date = detail.end_date
        if detail.weeks is not None:
            row.weeks = detail.weeks
        if raw_payload_id is not None:
            row.detail_raw_payload_id = raw_payload_id
        row.updated_at = utcnow()
        self.session.commit()
        self.session.refresh(row)
        return row

    def list(
        self,
        *,
        limit: int,
        offset: int,
        status: str | None = None,
        plan_type: str | None = None,
    ) -> tuple[list[TrainingPlan], int]:
        filters = []
        if status:
            filters.append(TrainingPlan.status == status)
        if plan_type:
            filters.append(TrainingPlan.plan_type == plan_type)
        total = self.session.scalar(
            select(func.count()).select_from(TrainingPlan).where(*filters)
        )
        rows = self.session.scalars(
            select(TrainingPlan)
            .where(*filters)
            .order_by(TrainingPlan.start_date.desc(), TrainingPlan.id.desc())
            .limit(limit)
            .offset(offset)
        ).all()
        return list(rows), int(total or 0)


class ScheduleRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def upsert(self, record: ScheduleRecord, *, raw_payload_id: int | None) -> tuple[ScheduledWorkout, bool]:
        key = external_key(record)
        row = self.session.scalar(
            select(ScheduledWorkout).where(ScheduledWorkout.external_key == key)
        )
        created = row is None
        if row is None:
            row = ScheduledWorkout(external_key=key, date=record.date, name=record.name)
            self.session.add(row)
        row.date = record.date
        row.name = record.name
        row.plan_external_id = record.plan_external_id
        row.id_in_plan = record.id_in_plan
        if record.estimated_seconds is not None:
            row.estimated_seconds = record.estimated_seconds
        if record.sport_type is not None:
            row.sport_type = record.sport_type
        if record.structure is not None:
            row.structure = record.structure
        if raw_payload_id is not None:
            row.raw_payload_id = raw_payload_id
        row.updated_at = utcnow()
        self.session.commit()
        self.session.refresh(row)
        return row, created

    def get(self, workout_id: int) -> ScheduledWorkout | None:
        return self.session.get(ScheduledWorkout, workout_id)

    def set_activity_link(
        self,
        workout_id: int,
        activity_id: int | None,
        *,
        mode: str,
    ) -> ScheduledWorkout | None:
        row = self.get(workout_id)
        if row is None:
            return None
        row.activity_id = activity_id
        row.activity_link_mode = mode
        row.updated_at = utcnow()
        self.session.commit()
        self.session.refresh(row)
        return row

    def apply_course(self, plan_external_id: str, course: PlanCourse) -> bool:
        row = self.session.scalar(
            select(ScheduledWorkout).where(
                ScheduledWorkout.plan_external_id == plan_external_id,
                ScheduledWorkout.date == course.date,
                ScheduledWorkout.name == course.name,
            )
        )
        if row is None:
            return False
        if course.sport_type is not None:
            row.sport_type = course.sport_type
        if course.status is not None:
            row.status = course.status
        if course.score is not None:
            row.score = course.score
        if course.structure is not None:
            row.structure = course.structure
        row.updated_at = utcnow()
        self.session.commit()
        return True

    def next_workout(
        self,
        after: date,
        *,
        include_same_day: bool,
        include_completed: bool,
    ) -> ScheduledWorkout | None:
        filters = [
            ScheduledWorkout.date >= after
            if include_same_day
            else ScheduledWorkout.date > after
        ]
        if not include_completed:
            filters.append(
                or_(
                    ScheduledWorkout.status.is_(None),
                    ScheduledWorkout.status != "Completed",
                )
            )
        return self.session.scalar(
            select(ScheduledWorkout)
            .where(*filters)
            .order_by(ScheduledWorkout.date.asc(), ScheduledWorkout.id.asc())
            .limit(1)
        )

    def list(
        self,
        *,
        limit: int,
        offset: int,
        from_date: date | None = None,
        to_date: date | None = None,
        sport_type: int | None = None,
    ) -> tuple[list[ScheduledWorkout], int]:
        filters = []
        if from_date is not None:
            filters.append(ScheduledWorkout.date >= from_date)
        if to_date is not None:
            filters.append(ScheduledWorkout.date <= to_date)
        if sport_type is not None:
            filters.append(
                ScheduledWorkout.sport_type.in_(planned_sport_codes(sport_type))
            )
        total = self.session.scalar(
            select(func.count()).select_from(ScheduledWorkout).where(*filters)
        )
        rows = self.session.scalars(
            select(ScheduledWorkout)
            .where(*filters)
            .order_by(ScheduledWorkout.date.asc(), ScheduledWorkout.id.asc())
            .limit(limit)
            .offset(offset)
        ).all()
        return list(rows), int(total or 0)


def external_key(record: ScheduleRecord) -> str:
    if record.plan_external_id and record.id_in_plan is not None:
        return f"plan:{record.plan_external_id}:{record.id_in_plan}"
    if record.id_in_plan is not None:
        return f"standalone:{record.id_in_plan}"
    if record.plan_external_id:
        return f"plan:{record.plan_external_id}:{record.date.isoformat()}:{record.name}"
    return f"date:{record.date.isoformat()}:{record.name}"
