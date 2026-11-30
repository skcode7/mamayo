from __future__ import annotations

from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..models import HealthDaily, HealthTimeseries

DAILY_FIELDS = {
    "steps",
    "calories",
    "exercise_minutes",
    "floors",
    "stress_avg",
    "sleep_total_minutes",
    "sleep_deep_minutes",
    "sleep_light_minutes",
    "sleep_rem_minutes",
    "sleep_awake_minutes",
    "sleep_deep_pct",
    "sleep_light_pct",
    "sleep_rem_pct",
    "sleep_awake_pct",
    "sleep_score",
    "naps_minutes",
    "sleep_hr_avg",
    "sleep_hr_min",
    "sleep_hr_max",
    "hrv_avg_ms",
    "hrv_baseline_ms",
    "hrv_normal_min_ms",
    "hrv_normal_max_ms",
    "hrv_status",
    "resting_hr",
    "avg_hr",
    "min_hr",
    "max_hr",
    "recovery_pct",
    "recovery_level",
    "recovery_eta_minutes",
}


class HealthRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def upsert_daily(
        self,
        day: date,
        values: dict,
        *,
        raw_payload_id: int | None = None,
    ) -> tuple[HealthDaily, bool]:
        row = self.session.scalar(select(HealthDaily).where(HealthDaily.date == day))
        created = row is None
        if row is None:
            row = HealthDaily(date=day)
            self.session.add(row)
        for key, value in values.items():
            if key in DAILY_FIELDS and value is not None:
                setattr(row, key, value)
        if raw_payload_id is not None:
            row.raw_payload_id = raw_payload_id
        self.session.commit()
        self.session.refresh(row)
        return row, created

    def upsert_timeseries(
        self,
        day: date,
        metric: str,
        payload: dict,
        *,
        raw_payload_id: int | None = None,
    ) -> HealthTimeseries:
        row = self.session.scalar(
            select(HealthTimeseries).where(
                HealthTimeseries.date == day,
                HealthTimeseries.metric == metric,
            )
        )
        if row is None:
            row = HealthTimeseries(date=day, metric=metric, payload=payload)
            self.session.add(row)
        row.payload = payload
        if raw_payload_id is not None:
            row.raw_payload_id = raw_payload_id
        self.session.commit()
        self.session.refresh(row)
        return row

    def list_daily(
        self,
        *,
        limit: int,
        offset: int,
        from_date: date | None = None,
        to_date: date | None = None,
        hrv_only: bool = False,
    ) -> tuple[list[HealthDaily], int]:
        filters = []
        if from_date is not None:
            filters.append(HealthDaily.date >= from_date)
        if to_date is not None:
            filters.append(HealthDaily.date <= to_date)
        if hrv_only:
            filters.append(HealthDaily.hrv_avg_ms.is_not(None))
        total = self.session.scalar(
            select(func.count()).select_from(HealthDaily).where(*filters)
        )
        rows = self.session.scalars(
            select(HealthDaily)
            .where(*filters)
            .order_by(HealthDaily.date.desc())
            .limit(limit)
            .offset(offset)
        ).all()
        return list(rows), int(total or 0)
