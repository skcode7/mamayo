from __future__ import annotations

from fastapi import Depends

from ..health.deps import get_health_sync_service
from ..health.sync import HealthSyncService
from ..plans.deps import get_plan_sync_service
from ..plans.sync import PlanSyncService
from ..sports.deps import get_sync_service
from ..sports.sync import SyncService
from .service import ManualSyncService


def get_manual_sync_service(
    activities: SyncService = Depends(get_sync_service),
    health: HealthSyncService = Depends(get_health_sync_service),
    plans: PlanSyncService = Depends(get_plan_sync_service),
) -> ManualSyncService:
    return ManualSyncService(activities, health, plans)
