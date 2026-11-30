from __future__ import annotations

import asyncio
from datetime import date

import pytest
from sqlalchemy import func, select

from app.coros.mcp import McpError
from app.coros.tokens import CorosNotConnectedError
from app.models import CorosRawPayload, ScheduledWorkout, SyncRun, TrainingPlan
from app.plans.base import PlanBatch, PlanCourse, PlanDetail, PlanRecord, ScheduleRecord
from app.plans.sync import PlanSyncService
from app.sports.sync import SyncError


class FakeSource:
    def __init__(self, batch: PlanBatch | None = None, error: Exception | None = None) -> None:
        self.batch = batch
        self.error = error

    async def fetch_plans(self, start_date, end_date) -> PlanBatch:
        if self.error:
            raise self.error
        return self.batch


def batch() -> PlanBatch:
    return PlanBatch(
        plans=[
            PlanRecord(
                external_id="plan-1",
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
        ],
        sessions=[
            ScheduleRecord(
                date=date(2026, 11, 23),
                name="P10573",
                plan_external_id="plan-1",
                id_in_plan=1,
                estimated_seconds=2694,
            )
        ],
        details=[
            PlanDetail(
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
                courses=[
                    PlanCourse(
                        date=date(2026, 11, 23),
                        day_no=0,
                        name="P10573",
                        sport_type=4,
                        status="Completed",
                        score=71.0,
                    )
                ],
            )
        ],
        raw={"queryTrainingPlanLibrary": [{"isError": False}]},
        warnings=[],
    )


def run_sync(service: PlanSyncService):
    return asyncio.run(
        service.sync_plans(
            start_date=date(2026, 11, 23), end_date=date(2026, 12, 20)
        )
    )


def test_sync_plans_persists(session, settings) -> None:
    run = run_sync(PlanSyncService(session, settings, FakeSource(batch())))

    assert run.status == "completed"
    assert run.scope == "plans"
    assert run.found == 2
    assert session.scalar(select(func.count()).select_from(TrainingPlan)) == 1
    assert session.scalar(select(func.count()).select_from(ScheduledWorkout)) == 1
    assert session.scalar(select(func.count()).select_from(CorosRawPayload)) == 1

    plan = session.scalar(select(TrainingPlan))
    assert plan.score == 79.0
    assert plan.workouts_count == 1
    workout = session.scalar(select(ScheduledWorkout))
    assert workout.sport_type == 4
    assert workout.status == "Completed"


def test_second_sync_updates(session, settings) -> None:
    service = PlanSyncService(session, settings, FakeSource(batch()))
    run_sync(service)
    run = run_sync(service)

    assert run.created == 0
    assert run.updated == 2
    assert session.scalar(select(func.count()).select_from(TrainingPlan)) == 1
    assert session.scalar(select(func.count()).select_from(ScheduledWorkout)) == 1


def test_not_connected_returns_409(session, settings) -> None:
    service = PlanSyncService(
        session, settings, FakeSource(error=CorosNotConnectedError("sin conexión"))
    )
    with pytest.raises(SyncError) as excinfo:
        run_sync(service)
    assert excinfo.value.status_code == 409
    assert session.scalar(select(SyncRun)).status == "failed"


def test_mcp_error_returns_502(session, settings) -> None:
    service = PlanSyncService(session, settings, FakeSource(error=McpError("fallo")))
    with pytest.raises(SyncError) as excinfo:
        run_sync(service)
    assert excinfo.value.status_code == 502
