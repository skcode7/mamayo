from __future__ import annotations

from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..models import Competition
from ..time import utcnow
from .parser import CompetitionInput, normalize_name


class CompetitionRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def upsert(
        self, data: CompetitionInput, *, source: str = "manual"
    ) -> tuple[Competition, bool]:
        row = self._find(data.date, data.normalized_name, data.distance_meters)
        created = row is None
        if row is None:
            row = Competition(
                date=data.date,
                name=data.name,
                normalized_name=data.normalized_name,
                source=source,
            )
            self.session.add(row)
        self._apply(row, data, source=source)
        self.session.commit()
        self.session.refresh(row)
        return row, created

    def update(self, competition_id: int, values: dict) -> Competition | None:
        row = self.get(competition_id)
        if row is None:
            return None
        allowed = {
            "date",
            "name",
            "discipline",
            "distance_meters",
            "official_time_seconds",
            "pace_seconds_per_km",
            "overall_position",
            "category_position",
            "category",
            "location",
            "event_url",
            "notes",
            "source",
        }
        for key, value in values.items():
            if key in allowed and value is not None:
                setattr(row, key, value)
        if "name" in values and values["name"]:
            row.normalized_name = normalize_name(str(values["name"]))
        if "official_time_seconds" in values or "distance_meters" in values:
            if row.official_time_seconds and row.distance_meters:
                row.pace_seconds_per_km = round(
                    row.official_time_seconds / (row.distance_meters / 1000)
                )
        row.updated_at = utcnow()
        self.session.commit()
        self.session.refresh(row)
        return row

    def get(self, competition_id: int) -> Competition | None:
        return self.session.get(Competition, competition_id)

    def delete(self, competition_id: int) -> bool:
        row = self.get(competition_id)
        if row is None:
            return False
        self.session.delete(row)
        self.session.commit()
        return True

    def link_activity(self, competition_id: int, activity_id: int) -> Competition | None:
        row = self.get(competition_id)
        if row is None:
            return None
        row.activity_id = activity_id
        row.updated_at = utcnow()
        self.session.commit()
        self.session.refresh(row)
        return row

    def unlink_activity(self, competition_id: int) -> Competition | None:
        row = self.get(competition_id)
        if row is None:
            return None
        row.activity_id = None
        row.updated_at = utcnow()
        self.session.commit()
        self.session.refresh(row)
        return row

    def list(
        self,
        *,
        limit: int,
        offset: int,
        from_date: date | None = None,
        to_date: date | None = None,
        discipline: str | None = None,
        distance_meters: int | None = None,
    ) -> tuple[list[Competition], int]:
        filters = []
        if from_date is not None:
            filters.append(Competition.date >= from_date)
        if to_date is not None:
            filters.append(Competition.date <= to_date)
        if discipline:
            filters.append(Competition.discipline == discipline)
        if distance_meters is not None:
            filters.append(Competition.distance_meters == distance_meters)
        total = self.session.scalar(
            select(func.count()).select_from(Competition).where(*filters)
        )
        rows = self.session.scalars(
            select(Competition)
            .where(*filters)
            .order_by(Competition.date.desc(), Competition.id.desc())
            .limit(limit)
            .offset(offset)
        ).all()
        return list(rows), int(total or 0)

    def import_rows(
        self, rows: list[CompetitionInput], *, source: str = "csv"
    ) -> tuple[int, int]:
        created = 0
        updated = 0
        for data in rows:
            _, is_new = self.upsert(data, source=source)
            created += int(is_new)
            updated += int(not is_new)
        return created, updated

    def _find(
        self, day: date, normalized_name: str, distance_meters: int | None
    ) -> Competition | None:
        return self.session.scalar(
            select(Competition).where(
                Competition.date == day,
                Competition.normalized_name == normalized_name,
                Competition.distance_meters == distance_meters,
            )
        )

    @staticmethod
    def _apply(row: Competition, data: CompetitionInput, *, source: str) -> None:
        row.date = data.date
        row.name = data.name
        row.normalized_name = data.normalized_name
        row.discipline = data.discipline
        row.distance_meters = data.distance_meters
        row.official_time_seconds = data.official_time_seconds
        row.pace_seconds_per_km = data.pace_seconds_per_km
        row.overall_position = data.overall_position
        row.category_position = data.category_position
        row.category = data.category
        row.location = data.location
        row.event_url = data.event_url
        row.notes = data.notes
        row.source = source
        row.updated_at = utcnow()
