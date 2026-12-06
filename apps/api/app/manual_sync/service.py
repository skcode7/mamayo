from __future__ import annotations

import logging
from datetime import timedelta

from ..health.sync import HealthSyncService
from ..plans.sync import PlanSyncService
from ..sports.schemas import SyncRead
from ..sports.sync import SyncError, SyncService
from ..time import utcnow
from .schemas import ManualScopeRead, ManualSyncRead

logger = logging.getLogger(__name__)

DEFAULT_MANUAL_SYNC_DAYS = 5

SCOPE_LABELS = {
    "activities": "actividades",
    "health": "salud",
    "plans": "planes",
}


class ManualSyncService:
    def __init__(
        self,
        activities: SyncService,
        health: HealthSyncService,
        plans: PlanSyncService,
    ) -> None:
        self.activities = activities
        self.health = health
        self.plans = plans

    async def run(self, days: int = DEFAULT_MANUAL_SYNC_DAYS) -> ManualSyncRead:
        today = utcnow().date()
        actions = {
            "activities": lambda: self.activities.sync_activities(
                days=days, include_fit=True
            ),
            "health": lambda: self.health.sync_health(days=days),
            "plans": lambda: self.plans.sync_plans(
                start_date=today,
                end_date=today + timedelta(days=14),
            ),
        }
        scopes: dict[str, ManualScopeRead] = {}
        for name, action in actions.items():
            try:
                run = await action()
                scopes[name] = ManualScopeRead(
                    status=run.status,
                    run=SyncRead.from_run(run),
                    error=run.error,
                    code=None if run.status == "completed" else "sync_failed",
                )
            except SyncError as exc:
                scopes[name] = ManualScopeRead(
                    status="failed",
                    run=None,
                    error=str(exc),
                    code=exc.code,
                )
            except Exception:  # noqa: BLE001
                logger.exception(
                    "Fallo inesperado en el ámbito %s de la sincronización manual.",
                    name,
                )
                label = SCOPE_LABELS.get(name, name)
                scopes[name] = ManualScopeRead(
                    status="failed",
                    run=None,
                    error=(
                        f"No se pudo completar la sincronización de {label}. "
                        "Intenta de nuevo."
                    ),
                    code="scope_failed",
                )
        successful = sum(
            1 for scope in scopes.values() if scope.status == "completed"
        )
        if successful == len(scopes):
            status = "completed"
        elif successful:
            status = "partial"
        else:
            status = "failed"
        return ManualSyncRead(status=status, scopes=scopes)
