from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Protocol


@dataclass
class HealthBatch:
    daily: dict[date, dict]
    timeseries: dict[tuple[date, str], dict]
    raw: dict[str, list[dict]]
    warnings: list[str]


class HealthDataSource(Protocol):
    async def fetch_health(self, start_date: date, end_date: date) -> HealthBatch: ...
