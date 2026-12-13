from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ..models import WorkoutSuggestion

SPORTS = ("running", "trail", "cycling", "strength", "gym_cardio")
PHASE_KINDS = ("warmup", "work", "recovery", "cooldown", "block")


class SuggestionPhase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["warmup", "work", "recovery", "cooldown", "block"]
    target: str | None = Field(default=None, max_length=64)
    distance_meters: int | None = Field(default=None, ge=0, le=200_000)
    duration_seconds: int | None = Field(default=None, ge=0, le=36_000)
    intensity: str | None = Field(default=None, max_length=64)
    notes: str | None = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def has_target(self) -> SuggestionPhase:
        if (
            self.target is None
            and self.distance_meters is None
            and self.duration_seconds is None
        ):
            raise ValueError("Cada fase necesita objetivo, distancia o duración.")
        return self


class SuggestionContent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sport: Literal["running", "trail", "cycling", "strength", "gym_cardio"]
    title: str = Field(min_length=1, max_length=128)
    duration_seconds: int = Field(ge=300, le=36_000)
    intensity: str | None = Field(default=None, max_length=64)
    summary: str = Field(min_length=1, max_length=1000)
    rationale: str = Field(min_length=1, max_length=2000)
    phases: list[SuggestionPhase] = Field(min_length=1, max_length=12)

    @model_validator(mode="after")
    def strength_without_exercises(self) -> SuggestionContent:
        if self.sport == "strength":
            if any(phase.distance_meters is not None for phase in self.phases):
                raise ValueError(
                    "La fuerza no debe usar distancias ni ejercicios inventados."
                )
        return self


class SuggestionCreate(BaseModel):
    target_date: date | None = None


class WorkoutSuggestionRead(BaseModel):
    id: int
    target_date: date
    status: str
    sport: str
    title: str
    summary: str
    rationale: str
    duration_seconds: int | None
    intensity: str | None
    phases: list[dict]
    scheduled_workout_id: int | None
    provider: str
    model: str
    error: str | None
    created_at: datetime
    decided_at: datetime | None

    @classmethod
    def from_row(cls, row: WorkoutSuggestion) -> WorkoutSuggestionRead:
        return cls(
            id=row.id,
            target_date=row.target_date,
            status=row.status,
            sport=row.sport,
            title=row.title,
            summary=row.summary,
            rationale=row.rationale,
            duration_seconds=row.duration_seconds,
            intensity=row.intensity,
            phases=list(row.phases or []),
            scheduled_workout_id=row.scheduled_workout_id,
            provider=row.provider,
            model=row.model,
            error=row.error,
            created_at=row.created_at,
            decided_at=row.decided_at,
        )


class SuggestionLatestRead(BaseModel):
    suggestion: WorkoutSuggestionRead | None
