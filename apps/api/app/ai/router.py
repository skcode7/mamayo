from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..deps import get_db
from .repository import AIModelRepository
from .schemas import AIModelCreate, AIModelList, AIModelRead, AIModelUpdate

router = APIRouter(prefix="/ai", tags=["ai"])


@router.get("/models", response_model=AIModelList)
def list_models(
    use_type: str | None = Query(None),
    db: Session = Depends(get_db),
) -> AIModelList:
    rows = AIModelRepository(db).list(use_type)
    return AIModelList(
        items=[AIModelRead.from_row(row) for row in rows],
        total=len(rows),
    )


@router.post("/models", response_model=AIModelRead, status_code=201)
def create_model(
    payload: AIModelCreate,
    db: Session = Depends(get_db),
) -> AIModelRead:
    try:
        row = AIModelRepository(db).create(payload.model_dump())
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409, detail="El modelo ya está configurado."
        ) from exc
    return AIModelRead.from_row(row)


@router.patch("/models/{model_id}", response_model=AIModelRead)
def update_model(
    model_id: int,
    payload: AIModelUpdate,
    db: Session = Depends(get_db),
) -> AIModelRead:
    values = payload.model_dump(exclude_unset=True)
    row = AIModelRepository(db).update(model_id, values)
    if row is None:
        raise HTTPException(status_code=404, detail="Modelo de IA no encontrado.")
    return AIModelRead.from_row(row)


@router.delete("/models/{model_id}", status_code=204)
def delete_model(
    model_id: int,
    db: Session = Depends(get_db),
) -> None:
    if not AIModelRepository(db).delete(model_id):
        raise HTTPException(status_code=404, detail="Modelo de IA no encontrado.")
