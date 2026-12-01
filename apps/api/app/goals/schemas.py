from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, Field


class WeekProgress(BaseModel):
    from_date: date = Field(serialization_alias="from")
    to_date: date = Field(serialization_alias="to")
    distance_meters: int


class WeeklyGoalRead(BaseModel):
    target_distance_meters: int | None
    current_week: WeekProgress
    previous_week: WeekProgress
    updated_at: datetime | None


class WeeklyGoalUpdate(BaseModel):
    target_distance_meters: int = Field(gt=0, le=1_000_000)
