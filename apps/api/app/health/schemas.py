from __future__ import annotations

from datetime import date

from pydantic import BaseModel

from ..models import HealthDaily


class HealthDailyRead(BaseModel):
    date: date
    steps: int | None
    calories: int | None
    exercise_minutes: int | None
    floors: int | None
    stress_avg: int | None
    sleep_total_minutes: int | None
    sleep_deep_minutes: int | None
    sleep_light_minutes: int | None
    sleep_rem_minutes: int | None
    sleep_awake_minutes: int | None
    sleep_deep_pct: int | None
    sleep_light_pct: int | None
    sleep_rem_pct: int | None
    sleep_awake_pct: int | None
    sleep_score: int | None
    naps_minutes: int | None
    sleep_hr_avg: int | None
    sleep_hr_min: int | None
    sleep_hr_max: int | None
    hrv_avg_ms: int | None
    hrv_baseline_ms: int | None
    hrv_normal_min_ms: int | None
    hrv_normal_max_ms: int | None
    hrv_status: str | None
    resting_hr: int | None
    avg_hr: int | None
    min_hr: int | None
    max_hr: int | None
    recovery_pct: int | None
    recovery_level: str | None
    recovery_eta_minutes: int | None

    @classmethod
    def from_row(cls, row: HealthDaily) -> HealthDailyRead:
        return cls(**{field: getattr(row, field) for field in cls.model_fields})


class HealthList(BaseModel):
    items: list[HealthDailyRead]
    total: int
    limit: int
    offset: int
