from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class AuthSetupRequest(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    setup_token: str = Field(min_length=1, max_length=255)


class AuthVerifyRequest(BaseModel):
    code: int = Field(ge=0, le=999999)


class AuthStatusRead(BaseModel):
    setup_required: bool
    authenticated: bool
    expires_at: datetime | None


class AuthSessionRead(BaseModel):
    authenticated: bool
    expires_at: datetime


class AuthMessage(BaseModel):
    message: str
