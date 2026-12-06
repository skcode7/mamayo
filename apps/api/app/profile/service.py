from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..auth.repository import AuthConfigRepository
from ..config import Settings
from ..goals.repository import WeeklyGoalRepository
from ..goals.service import week_start
from ..models import HealthDaily, UserProfile
from ..sports.coros import CorosMCPDataSource
from ..time import local_date, utcnow
from .coros import parse_fitness_assessment, parse_user_info
from .repository import (
    BodyMeasurementRepository,
    FitnessSnapshotRepository,
    UserProfileRepository,
)
from .schemas import (
    ApplyImportRequest,
    FitnessInput,
    FitnessRead,
    HealthHistoryRead,
    HealthPageRead,
    HistoryRead,
    ImportRead,
    OnboardingRequest,
    ProfileRead,
    ProfileUpdate,
    WeightCreate,
    WeightRead,
)


class ProfileNotFoundError(RuntimeError):
    pass


class ProfileValidationError(RuntimeError):
    pass


class OnboardingClosedError(RuntimeError):
    pass


def compute_hr_zones(max_hr: int) -> list[dict]:
    ranges = [
        (1, 0.50, 0.60, "Recuperación"),
        (2, 0.60, 0.70, "Aeróbico suave"),
        (3, 0.70, 0.80, "Aeróbico"),
        (4, 0.80, 0.90, "Umbral"),
        (5, 0.90, 1.00, "Máximo"),
    ]
    return [
        {
            "zone": zone,
            "min_bpm": round(max_hr * low),
            "max_bpm": round(max_hr * high),
            "label": label,
        }
        for zone, low, high, label in ranges
    ]


class ProfileService:
    def __init__(
        self,
        session: Session,
        settings: Settings,
        data_source: CorosMCPDataSource,
    ) -> None:
        self.session = session
        self.settings = settings
        self.data_source = data_source
        self.profiles = UserProfileRepository(session)
        self.weights = BodyMeasurementRepository(session)
        self.fitness = FitnessSnapshotRepository(session)
        self.goals = WeeklyGoalRepository(session)
        self.auth = AuthConfigRepository(session)

    def email(self) -> str | None:
        if self.settings.auth_email:
            return self.settings.auth_email.strip().lower()
        row = self.auth.get()
        return row.owner_email if row is not None else None

    def _today(self, timezone: str | None) -> date:
        return local_date(timezone, utcnow())

    def get(self) -> ProfileRead:
        row = self.profiles.get()
        latest = self.weights.latest()
        return self._read(row, latest.weight_kg if latest else None)

    def update(self, payload: ProfileUpdate) -> ProfileRead:
        row = self.profiles.get()
        if row is None:
            raise ProfileNotFoundError("Completa el onboarding del perfil.")
        values = payload.model_dump(exclude_unset=True)
        if not values.get("timezone"):
            values["timezone"] = "America/Guayaquil"
        if not values.get("units"):
            values["units"] = "metric"
        if "max_hr" in values and values["max_hr"] and "hr_zones" not in values:
            values["hr_zones"] = compute_hr_zones(values["max_hr"])
        saved = self.profiles.save(values)
        latest = self.weights.latest()
        return self._read(saved, latest.weight_kg if latest else None)

    async def import_coros(self) -> ImportRead:
        user_text = await self.data_source.fetch_user_info()
        fitness_text = await self.data_source.fetch_fitness_assessment()
        user = parse_user_info(user_text)
        fitness = parse_fitness_assessment(fitness_text)
        has_fitness = any(
            value not in (None, {}) for value in fitness.values()
        )
        return ImportRead(
            email=self.email(),
            nickname=user["nickname"],
            height_cm=user["height_cm"],
            weight_kg=user["weight_kg"],
            birth_date=user["birth_date"],
            gender=user["gender"],
            fitness=FitnessInput(**fitness) if has_fitness else None,
        )

    def apply_import(self, payload: ApplyImportRequest) -> ProfileRead:
        row = self.profiles.get()
        if row is None:
            raise ProfileNotFoundError("Completa el onboarding del perfil.")
        values = payload.model_dump(
            exclude_unset=True,
            exclude={"weight_kg", "fitness"},
        )
        values = {key: value for key, value in values.items() if value is not None}
        if values:
            self.profiles.save(values)
        today = self._today(row.timezone)
        if payload.weight_kg is not None:
            self.weights.add(
                measured_on=today,
                weight_kg=float(payload.weight_kg),
                body_fat_pct=None,
                notes="COROS",
            )
        if payload.fitness is not None:
            self._save_fitness(payload.fitness, today)
        return self.get()

    async def onboarding(self, payload: OnboardingRequest) -> ProfileRead:
        existing = self.profiles.get()
        if existing is not None and existing.onboarding_completed_at is not None:
            raise OnboardingClosedError("El onboarding ya está completo.")
        values = payload.model_dump(exclude_unset=True)
        weight = values.pop("weight_kg", None)
        goal = values.pop("weekly_goal_target_meters", None)
        fitness = values.pop("fitness", None)
        if not values.get("nickname"):
            raise ProfileValidationError("El nickname es obligatorio.")
        if not values.get("height_cm"):
            raise ProfileValidationError("La altura es obligatoria.")
        if not values.get("birth_date"):
            raise ProfileValidationError("La fecha de nacimiento es obligatoria.")
        if not values.get("gender"):
            raise ProfileValidationError("El género es obligatorio.")
        if weight is None:
            raise ProfileValidationError("El peso es obligatorio.")
        if not values.get("timezone"):
            values["timezone"] = "America/Guayaquil"
        if not values.get("units"):
            values["units"] = "metric"
        if values.get("max_hr") and not values.get("hr_zones"):
            values["hr_zones"] = compute_hr_zones(int(values["max_hr"]))
        saved = self.profiles.save(values, complete=True)
        today = self._today(values.get("timezone"))
        self.weights.add(
            measured_on=today,
            weight_kg=float(weight),
            body_fat_pct=None,
            notes="Onboarding",
        )
        if fitness:
            self._save_fitness(
                FitnessInput(**fitness) if isinstance(fitness, dict) else fitness,
                today,
            )
        if goal:
            self.goals.upsert(week_start(today), int(goal))
        return self._read(saved, float(weight))

    def add_weight(self, payload: WeightCreate) -> WeightRead:
        row = self.weights.add(
            measured_on=payload.measured_on,
            weight_kg=payload.weight_kg,
            body_fat_pct=payload.body_fat_pct,
            muscle_mass_kg=payload.muscle_mass_kg,
            body_water_pct=payload.body_water_pct,
            bone_mass_kg=payload.bone_mass_kg,
            visceral_fat=payload.visceral_fat,
            bmr_kcal=payload.bmr_kcal,
            metabolic_age=payload.metabolic_age,
            protein_pct=payload.protein_pct,
            notes=payload.notes,
        )
        return self._weight_read(row)

    def list_weight(self) -> list[WeightRead]:
        return [self._weight_read(row) for row in self.weights.list()]

    def _weight_read(self, row) -> WeightRead:
        return WeightRead(
            id=row.id,
            measured_on=row.measured_on,
            weight_kg=row.weight_kg,
            body_fat_pct=row.body_fat_pct,
            muscle_mass_kg=row.muscle_mass_kg,
            body_water_pct=row.body_water_pct,
            bone_mass_kg=row.bone_mass_kg,
            visceral_fat=row.visceral_fat,
            bmr_kcal=row.bmr_kcal,
            metabolic_age=row.metabolic_age,
            protein_pct=row.protein_pct,
            notes=row.notes,
        )

    def history(self, days: int) -> HistoryRead:
        row = self.profiles.get()
        today = self._today(row.timezone if row else None)
        start = today - timedelta(days=days - 1)
        health = self.session.scalars(
            select(HealthDaily)
            .where(HealthDaily.date >= start, HealthDaily.date <= today)
            .order_by(HealthDaily.date.desc())
        ).all()
        return HistoryRead(
            from_date=start,
            to_date=today,
            weights=[
                self._weight_read(row)
                for row in self.weights.list(from_date=start, to_date=today)
            ],
            fitness=[
                FitnessRead(
                    id=row.id,
                    captured_on=row.captured_on,
                    vo2max=row.vo2max,
                    running_level=row.running_level,
                    threshold_pace_seconds_per_km=row.threshold_pace_seconds_per_km,
                    predictions=row.predictions,
                    source=row.source,
                )
                for row in self.fitness.list(from_date=start, to_date=today)
            ],
            health=[
                HealthHistoryRead(
                    date=row.date,
                    sleep_total_minutes=row.sleep_total_minutes,
                    hrv_avg_ms=row.hrv_avg_ms,
                    resting_hr=row.resting_hr,
                )
                for row in health
            ],
        )

    def health_page(self, *, offset: int, limit: int) -> HealthPageRead:
        total = (
            self.session.scalar(select(func.count()).select_from(HealthDaily)) or 0
        )
        rows = self.session.scalars(
            select(HealthDaily)
            .order_by(HealthDaily.date.desc())
            .offset(offset)
            .limit(limit)
        ).all()
        return HealthPageRead(
            items=[
                HealthHistoryRead(
                    date=row.date,
                    sleep_total_minutes=row.sleep_total_minutes,
                    hrv_avg_ms=row.hrv_avg_ms,
                    resting_hr=row.resting_hr,
                )
                for row in rows
            ],
            total=total,
            offset=offset,
            limit=limit,
            has_more=offset + len(rows) < total,
        )

    def _save_fitness(self, fitness: FitnessInput, captured_on: date) -> None:
        self.fitness.add(
            captured_on=captured_on,
            vo2max=fitness.vo2max,
            running_level=fitness.running_level,
            threshold_pace_seconds_per_km=fitness.threshold_pace_seconds_per_km,
            predictions=fitness.predictions,
            source="coros",
        )

    def _read(self, row: UserProfile | None, weight: float | None) -> ProfileRead:
        return ProfileRead(
            onboarding_required=row is None or row.onboarding_completed_at is None,
            email=self.email(),
            nickname=row.nickname if row else None,
            height_cm=row.height_cm if row else None,
            birth_date=row.birth_date if row else None,
            gender=row.gender if row else None,
            timezone=row.timezone if row else "America/Guayaquil",
            units=row.units if row else "metric",
            max_hr=row.max_hr if row else None,
            resting_hr=row.resting_hr if row else None,
            hr_zones=row.hr_zones if row else None,
            preferences=row.preferences if row else None,
            training_preferences=row.training_preferences if row else None,
            current_weight_kg=weight,
            onboarding_completed_at=row.onboarding_completed_at if row else None,
            updated_at=row.updated_at if row else None,
        )
