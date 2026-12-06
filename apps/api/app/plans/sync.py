from __future__ import annotations

from datetime import date

from sqlalchemy.orm import Session

from ..config import Settings
from ..models import SyncRun
from ..sports.repository import RawPayloadRepository, SyncRunRepository
from ..sports.sync import SyncError, classify_sync_error
from .base import PlanDataSource
from .repository import PlanRepository, ScheduleRepository


class PlanSyncService:
    def __init__(
        self,
        session: Session,
        settings: Settings,
        data_source: PlanDataSource,
    ) -> None:
        self.session = session
        self.settings = settings
        self.data_source = data_source

    async def sync_plans(self, *, start_date: date, end_date: date) -> SyncRun:
        runs = SyncRunRepository(self.session)
        days = (end_date - start_date).days + 1
        run = runs.start(scope="plans", days=days)
        try:
            return await self._run(run, start_date, end_date)
        except SyncError:
            raise
        except Exception as exc:
            error = classify_sync_error(exc, scope="plans")
            runs.fail(run, error.run_message)
            raise error from exc

    async def _run(self, run: SyncRun, start_date: date, end_date: date) -> SyncRun:
        batch = await self.data_source.fetch_plans(start_date, end_date)
        raw_repo = RawPayloadRepository(self.session)
        raw_ids: dict[str, int] = {}
        for tool, results in batch.raw.items():
            row = raw_repo.create(
                tool_name=tool,
                scope="plans",
                payload={"results": results},
                sync_run_id=run.id,
            )
            raw_ids[tool] = row.id

        plans = PlanRepository(self.session)
        created = 0
        updated = 0
        for plan in batch.plans:
            _, is_new = plans.upsert(
                plan, raw_payload_id=raw_ids.get("queryTrainingPlanLibrary")
            )
            created += int(is_new)
            updated += int(not is_new)

        sessions = ScheduleRepository(self.session)
        for session in batch.sessions:
            _, is_new = sessions.upsert(
                session, raw_payload_id=raw_ids.get("queryTrainingSchedule")
            )
            created += int(is_new)
            updated += int(not is_new)

        detail_raw_id = raw_ids.get("queryTrainingPlanDetails")
        for detail in batch.details:
            plans.apply_detail(detail, raw_payload_id=detail_raw_id)
            for course in detail.courses:
                sessions.apply_course(detail.external_id, course)

        return SyncRunRepository(self.session).finish(
            run,
            found=len(batch.plans) + len(batch.sessions),
            created=created,
            updated=updated,
            skipped=0,
            warnings=batch.warnings,
        )
