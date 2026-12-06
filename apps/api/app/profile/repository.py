from __future__ import annotations

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import BodyMeasurement, FitnessSnapshot, UserProfile
from ..time import utcnow


class UserProfileRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self) -> UserProfile | None:
        return self.session.scalar(
            select(UserProfile).order_by(UserProfile.id.asc()).limit(1)
        )

    def save(self, values: dict, *, complete: bool = False) -> UserProfile:
        row = self.get()
        if row is None:
            row = UserProfile()
            self.session.add(row)
        allowed = {
            "nickname",
            "height_cm",
            "birth_date",
            "gender",
            "timezone",
            "units",
            "max_hr",
            "resting_hr",
            "hr_zones",
            "preferences",
            "training_preferences",
        }
        for key, value in values.items():
            if key in allowed:
                setattr(row, key, value)
        if complete:
            row.onboarding_completed_at = utcnow()
        row.updated_at = utcnow()
        self.session.commit()
        self.session.refresh(row)
        return row


class BodyMeasurementRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(
        self,
        *,
        measured_on: date,
        weight_kg: float,
        body_fat_pct: float | None,
        muscle_mass_kg: float | None = None,
        body_water_pct: float | None = None,
        bone_mass_kg: float | None = None,
        visceral_fat: int | None = None,
        bmr_kcal: int | None = None,
        metabolic_age: int | None = None,
        protein_pct: float | None = None,
        notes: str | None = None,
    ) -> BodyMeasurement:
        row = BodyMeasurement(
            measured_on=measured_on,
            weight_kg=weight_kg,
            body_fat_pct=body_fat_pct,
            muscle_mass_kg=muscle_mass_kg,
            body_water_pct=body_water_pct,
            bone_mass_kg=bone_mass_kg,
            visceral_fat=visceral_fat,
            bmr_kcal=bmr_kcal,
            metabolic_age=metabolic_age,
            protein_pct=protein_pct,
            notes=notes,
        )
        self.session.add(row)
        self.session.commit()
        self.session.refresh(row)
        return row

    def latest(self) -> BodyMeasurement | None:
        return self.session.scalar(
            select(BodyMeasurement)
            .order_by(BodyMeasurement.measured_on.desc(), BodyMeasurement.id.desc())
            .limit(1)
        )

    def list(
        self, *, from_date: date | None = None, to_date: date | None = None
    ) -> list[BodyMeasurement]:
        filters = []
        if from_date is not None:
            filters.append(BodyMeasurement.measured_on >= from_date)
        if to_date is not None:
            filters.append(BodyMeasurement.measured_on <= to_date)
        return list(
            self.session.scalars(
                select(BodyMeasurement)
                .where(*filters)
                .order_by(
                    BodyMeasurement.measured_on.desc(), BodyMeasurement.id.desc()
                )
            ).all()
        )


class FitnessSnapshotRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(
        self,
        *,
        captured_on: date,
        vo2max: float | None,
        running_level: int | None,
        threshold_pace_seconds_per_km: int | None,
        predictions: dict | None,
        source: str = "coros",
    ) -> FitnessSnapshot:
        row = FitnessSnapshot(
            captured_on=captured_on,
            vo2max=vo2max,
            running_level=running_level,
            threshold_pace_seconds_per_km=threshold_pace_seconds_per_km,
            predictions=predictions,
            source=source,
        )
        self.session.add(row)
        self.session.commit()
        self.session.refresh(row)
        return row

    def list(
        self, *, from_date: date | None = None, to_date: date | None = None
    ) -> list[FitnessSnapshot]:
        filters = []
        if from_date is not None:
            filters.append(FitnessSnapshot.captured_on >= from_date)
        if to_date is not None:
            filters.append(FitnessSnapshot.captured_on <= to_date)
        return list(
            self.session.scalars(
                select(FitnessSnapshot)
                .where(*filters)
                .order_by(
                    FitnessSnapshot.captured_on.desc(), FitnessSnapshot.id.desc()
                )
            ).all()
        )
