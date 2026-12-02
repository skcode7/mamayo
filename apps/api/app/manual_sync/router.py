from __future__ import annotations

from fastapi import APIRouter, Depends

from .deps import get_manual_sync_service
from .schemas import ManualSyncRead
from .service import ManualSyncService

router = APIRouter(tags=["sync"])


@router.post("/sync/manual", response_model=ManualSyncRead)
async def manual_sync(
    service: ManualSyncService = Depends(get_manual_sync_service),
) -> ManualSyncRead:
    return await service.run()
