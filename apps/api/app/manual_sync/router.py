from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from .deps import get_manual_sync_service
from .schemas import ManualSyncRead
from .service import DEFAULT_MANUAL_SYNC_DAYS, ManualSyncService

router = APIRouter(tags=["sync"])


@router.post("/sync/manual", response_model=ManualSyncRead)
async def manual_sync(
    days: int = Query(DEFAULT_MANUAL_SYNC_DAYS, ge=1, le=90),
    service: ManualSyncService = Depends(get_manual_sync_service),
) -> ManualSyncRead:
    return await service.run(days=days)
