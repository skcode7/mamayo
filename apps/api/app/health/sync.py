from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy.orm import Session

from ..config import Settings
from ..coros.tokens import CorosNotConnectedError
from ..coros.mcp import McpError
from ..models import SyncRun
from ..sports.repository import RawPayloadRepository, SyncRunRepository
from ..sports.sync import SyncError
from .base import HealthDataSource
from .repository import HealthRepository

TOOL_METRICS = {
    "sleep_hrv": "querySleepHrv",
    "health_check": "queryHealthCheckTimeSeries",
    "stress_timeseries": "queryStressTimeSeries",
}


class HealthSyncService:
    def __init__(
        self,
        session: Session,
        settings: Settings,
        data_source: HealthDataSource,
    ) -> None:
        self.session = session
        self.settings = settings
        self.data_source = data_source

    async def sync_health(self, *, days: int) -> SyncRun:
        runs = SyncRunRepository(self.session)
        run = runs.start(scope="health", days=days)
        try:
            return await self._run(run, days)
        except SyncError:
            raise
        except CorosNotConnectedError as exc:
            runs.fail(run, "COROS no está conectado.")
            raise SyncError("COROS no está conectado.", status_code=409) from exc
        except McpError as exc:
            runs.fail(run, "Fallo del MCP de COROS.")
            raise SyncError("Fallo del MCP de COROS.", status_code=502) from exc
        except Exception as exc:
            runs.fail(run, "Fallo inesperado durante la sincronización de salud.")
            raise SyncError(
                "Fallo inesperado durante la sincronización de salud.", status_code=502
            ) from exc

    async def _run(self, run: SyncRun, days: int) -> SyncRun:
        end_date = date.today()
        start_date = end_date - timedelta(days=days - 1)
        batch = await self.data_source.fetch_health(start_date, end_date)

        raw_ids: dict[str, int] = {}
        raw_repo = RawPayloadRepository(self.session)
        for tool, results in batch.raw.items():
            row = raw_repo.create(
                tool_name=tool,
                scope="health",
                payload={"results": results},
                sync_run_id=run.id,
            )
            raw_ids[tool] = row.id

        health = HealthRepository(self.session)
        default_raw = raw_ids.get("queryDailyHealthData") or next(
            iter(raw_ids.values()), None
        )
        created = 0
        updated = 0
        for day, values in batch.daily.items():
            _, is_new = health.upsert_daily(day, values, raw_payload_id=default_raw)
            if is_new:
                created += 1
            else:
                updated += 1

        for (day, metric), payload in batch.timeseries.items():
            tool = TOOL_METRICS.get(metric)
            health.upsert_timeseries(
                day,
                metric,
                payload,
                raw_payload_id=raw_ids.get(tool) if tool else default_raw,
            )

        return SyncRunRepository(self.session).finish(
            run,
            found=len(batch.daily),
            created=created,
            updated=updated,
            skipped=0,
            warnings=batch.warnings,
        )
