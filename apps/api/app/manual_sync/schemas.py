from __future__ import annotations

from pydantic import BaseModel

from ..sports.schemas import SyncRead


class ManualScopeRead(BaseModel):
    status: str
    run: SyncRead | None = None
    error: str | None = None
    code: str | None = None


class ManualSyncRead(BaseModel):
    status: str
    scopes: dict[str, ManualScopeRead]
