from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

from ..deps import get_db
from ..sports.repository import ActivityRepository
from .parser import CompetitionInput, normalize_name, parse_csv
from .repository import CompetitionRepository
from .schemas import (
    CompetitionCreate,
    CompetitionList,
    CompetitionRead,
    CompetitionUpdate,
    ImportErrorRead,
    ImportResult,
    LinkRequest,
)

router = APIRouter(prefix="/competitions", tags=["competitions"])


def _input(payload: CompetitionCreate) -> CompetitionInput:
    pace = payload.pace_seconds_per_km
    if pace is None and payload.official_time_seconds and payload.distance_meters:
        pace = round(payload.official_time_seconds / (payload.distance_meters / 1000))
    return CompetitionInput(
        date=payload.date,
        name=payload.name,
        normalized_name=normalize_name(payload.name),
        discipline=payload.discipline or "running",
        distance_meters=payload.distance_meters,
        official_time_seconds=payload.official_time_seconds,
        pace_seconds_per_km=pace,
        overall_position=payload.overall_position,
        category_position=payload.category_position,
        category=payload.category,
        location=payload.location,
        event_url=payload.event_url,
        notes=payload.notes,
    )


@router.post("", response_model=CompetitionRead, status_code=201)
def create_competition(
    payload: CompetitionCreate, db: Session = Depends(get_db)
) -> CompetitionRead:
    row, _ = CompetitionRepository(db).upsert(_input(payload), source="manual")
    return CompetitionRead.from_row(row)


@router.get("", response_model=CompetitionList)
def list_competitions(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    from_date: date | None = Query(None, alias="from"),
    to_date: date | None = Query(None, alias="to"),
    discipline: str | None = None,
    distance_meters: int | None = Query(None, ge=0),
    db: Session = Depends(get_db),
) -> CompetitionList:
    rows, total = CompetitionRepository(db).list(
        limit=limit,
        offset=offset,
        from_date=from_date,
        to_date=to_date,
        discipline=discipline,
        distance_meters=distance_meters,
    )
    return CompetitionList(
        items=[CompetitionRead.from_row(row) for row in rows],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/{competition_id}", response_model=CompetitionRead)
def get_competition(
    competition_id: int, db: Session = Depends(get_db)
) -> CompetitionRead:
    row = CompetitionRepository(db).get(competition_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Competencia no encontrada.")
    return CompetitionRead.from_row(row)


@router.patch("/{competition_id}", response_model=CompetitionRead)
def update_competition(
    competition_id: int,
    payload: CompetitionUpdate,
    db: Session = Depends(get_db),
) -> CompetitionRead:
    values = payload.model_dump(exclude_unset=True)
    row = CompetitionRepository(db).update(competition_id, values)
    if row is None:
        raise HTTPException(status_code=404, detail="Competencia no encontrada.")
    return CompetitionRead.from_row(row)


@router.delete("/{competition_id}", status_code=204)
def delete_competition(competition_id: int, db: Session = Depends(get_db)) -> None:
    if not CompetitionRepository(db).delete(competition_id):
        raise HTTPException(status_code=404, detail="Competencia no encontrada.")


@router.post("/import", response_model=ImportResult)
async def import_competitions(
    file: UploadFile = File(...), db: Session = Depends(get_db)
) -> ImportResult:
    content = await file.read()
    parsed = parse_csv(content)
    created, updated = CompetitionRepository(db).import_rows(parsed.rows)
    return ImportResult(
        created=created,
        updated=updated,
        skipped=len(parsed.errors),
        errors=[ImportErrorRead(line=error.line, message=error.message) for error in parsed.errors],
    )


@router.post("/{competition_id}/link", response_model=CompetitionRead)
def link_activity(
    competition_id: int, payload: LinkRequest, db: Session = Depends(get_db)
) -> CompetitionRead:
    competitions = CompetitionRepository(db)
    competition = competitions.get(competition_id)
    if competition is None:
        raise HTTPException(status_code=404, detail="Competencia no encontrada.")
    activity = ActivityRepository(db).get(payload.activity_id)
    if activity is None:
        raise HTTPException(status_code=404, detail="Actividad no encontrada.")
    try:
        _validate_link(competition.date, competition.discipline, activity)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    row = competitions.link_activity(competition_id, activity.id)
    return CompetitionRead.from_row(row)


@router.delete("/{competition_id}/link", response_model=CompetitionRead)
def unlink_activity(
    competition_id: int, db: Session = Depends(get_db)
) -> CompetitionRead:
    row = CompetitionRepository(db).unlink_activity(competition_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Competencia no encontrada.")
    return CompetitionRead.from_row(row)


def _validate_link(day: date, discipline: str | None, activity) -> None:
    if activity.started_at is not None and activity.started_at.date() != day:
        raise ValueError("La actividad no corresponde a la fecha de la competencia.")
    value = (discipline or "").lower()
    sport = activity.sport_type
    if "trail" in value and sport not in {102, 104, 105}:
        raise ValueError("La actividad no corresponde a trail running.")
    if "run" in value and "trail" not in value and sport not in {100, 101, 102, 103, 104, 105}:
        raise ValueError("La actividad no corresponde a running.")
    if "strength" in value and sport != 402:
        raise ValueError("La actividad no corresponde a fuerza.")
