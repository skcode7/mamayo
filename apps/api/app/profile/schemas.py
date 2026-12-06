from __future__ import annotations

from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field, field_validator

TrainingEquipment = Literal[
    "gym", "dumbbells", "barbell", "bands", "bodyweight", "treadmill", "bike"
]
TrainingSport = Literal["running", "strength", "cycling", "gym"]


class TrainingPreferences(BaseModel):
    available_weekdays: list[Annotated[int, Field(ge=0, le=6)]] = Field(
        default_factory=list
    )
    max_session_minutes: int | None = Field(default=None, ge=1, le=300)
    equipment: list[TrainingEquipment] = Field(default_factory=list)
    preferred_sports: list[TrainingSport] = Field(default_factory=list)
    notes: str | None = Field(default=None, max_length=2000)

    @field_validator("available_weekdays")
    @classmethod
    def unique_weekdays(cls, value: list[int]) -> list[int]:
        if len(set(value)) != len(value):
            raise ValueError("Los días disponibles no pueden repetirse.")
        return sorted(value)

    @field_validator("notes")
    @classmethod
    def blank_notes_as_none(cls, value: str | None) -> str | None:
        if value is None or not value.strip():
            return None
        return value.strip()


class FitnessInput(BaseModel):
    vo2max: float | None = None
    running_level: int | None = None
    threshold_pace_seconds_per_km: int | None = None
    predictions: dict | None = None


class FitnessRead(FitnessInput):
    id: int
    captured_on: date
    source: str


class WeightCreate(BaseModel):
    measured_on: date
    weight_kg: float = Field(gt=0)
    body_fat_pct: float | None = Field(default=None, ge=0, le=100)
    muscle_mass_kg: float | None = Field(default=None, gt=0, le=200)
    body_water_pct: float | None = Field(default=None, ge=0, le=100)
    bone_mass_kg: float | None = Field(default=None, gt=0, le=20)
    visceral_fat: int | None = Field(default=None, ge=1, le=60)
    bmr_kcal: int | None = Field(default=None, ge=500, le=5000)
    metabolic_age: int | None = Field(default=None, ge=5, le=120)
    protein_pct: float | None = Field(default=None, ge=0, le=100)
    notes: str | None = None


class WeightRead(BaseModel):
    id: int
    measured_on: date
    weight_kg: float
    body_fat_pct: float | None
    muscle_mass_kg: float | None
    body_water_pct: float | None
    bone_mass_kg: float | None
    visceral_fat: int | None
    bmr_kcal: int | None
    metabolic_age: int | None
    protein_pct: float | None
    notes: str | None


class ProfileRead(BaseModel):
    onboarding_required: bool
    email: str | None
    nickname: str | None
    height_cm: float | None
    birth_date: date | None
    gender: str | None
    timezone: str
    units: str
    max_hr: int | None
    resting_hr: int | None
    hr_zones: list[dict] | None
    preferences: dict | None
    training_preferences: TrainingPreferences | None
    current_weight_kg: float | None
    onboarding_completed_at: datetime | None
    updated_at: datetime | None


class ProfileUpdate(BaseModel):
    nickname: str | None = Field(default=None, max_length=128)
    height_cm: float | None = Field(default=None, gt=0, le=300)
    birth_date: date | None = None
    gender: str | None = Field(default=None, max_length=32)
    timezone: str | None = Field(default=None, max_length=64)
    units: str | None = Field(default=None, pattern="^(metric|imperial)$")
    max_hr: int | None = Field(default=None, ge=100, le=250)
    resting_hr: int | None = Field(default=None, ge=30, le=150)
    hr_zones: list[dict] | None = None
    preferences: dict | None = None
    training_preferences: TrainingPreferences | None = None


class OnboardingRequest(ProfileUpdate):
    weight_kg: float = Field(gt=0)
    weekly_goal_target_meters: int | None = Field(default=None, gt=0, le=1000000)
    fitness: FitnessInput | None = None


class ImportRead(BaseModel):
    email: str | None
    nickname: str | None
    height_cm: float | None
    weight_kg: float | None
    birth_date: date | None
    gender: str | None
    fitness: FitnessInput | None


class ApplyImportRequest(BaseModel):
    nickname: str | None = None
    height_cm: float | None = None
    birth_date: date | None = None
    gender: str | None = None
    weight_kg: float | None = Field(default=None, gt=0)
    fitness: FitnessInput | None = None


class HealthHistoryRead(BaseModel):
    date: date
    sleep_total_minutes: int | None
    hrv_avg_ms: int | None
    resting_hr: int | None


class HealthPageRead(BaseModel):
    items: list[HealthHistoryRead]
    total: int
    offset: int
    limit: int
    has_more: bool


class HistoryRead(BaseModel):
    from_date: date
    to_date: date
    weights: list[WeightRead]
    fitness: list[FitnessRead]
    health: list[HealthHistoryRead]
