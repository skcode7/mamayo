from __future__ import annotations

from collections.abc import Generator

from fastapi import Depends
from sqlalchemy.orm import Session

from ..deps import get_db
from .service import ChangelogService


def get_changelog_service(
    db: Session = Depends(get_db),
) -> Generator[ChangelogService, None, None]:
    service = ChangelogService(db)
    try:
        yield service
    finally:
        service.close()
