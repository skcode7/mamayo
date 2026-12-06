"""Reparsea los FIT guardados y completa `activity_fit_metrics`.

Uso:
    uv run python scripts/parse_fit_metrics.py --limit 50
    uv run python scripts/parse_fit_metrics.py --force
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import select  # noqa: E402
from sqlalchemy.orm import selectinload  # noqa: E402

from app.config import get_settings  # noqa: E402
from app.db import make_engine, make_session_factory  # noqa: E402
from app.models import Activity  # noqa: E402
from app.sports.fit_metrics import PARSER_VERSION, parse_fit_bytes  # noqa: E402
from app.sports.repository import FitMetricsRepository  # noqa: E402
from app.storage.s3 import S3Storage  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=50)
    parser.add_argument(
        "--force",
        action="store_true",
        help="Reparsea aunque ya exista un registro.",
    )
    args = parser.parse_args()

    settings = get_settings()
    engine = make_engine(settings.database_url)
    session_factory = make_session_factory(engine)
    s3 = S3Storage(settings)
    summary = {
        "processed": 0,
        "parsed": 0,
        "skipped": 0,
        "failed": 0,
        "no_file": 0,
        "errors": [],
    }

    if not s3.enabled:
        print(json.dumps({**summary, "error": "S3 no configurado."}, indent=2))
        return 1

    try:
        with session_factory() as session:
            repo = FitMetricsRepository(session)
            rows = session.scalars(
                select(Activity)
                .where(Activity.deleted_at.is_(None))
                .options(selectinload(Activity.file))
                .order_by(Activity.started_at.desc())
            ).all()
            for activity in rows:
                if activity.file is None:
                    summary["no_file"] += 1
                    continue
                existing = repo.get(activity.id)
                if (
                    existing is not None
                    and existing.status == "parsed"
                    and existing.parser_version >= PARSER_VERSION
                    and not args.force
                ):
                    summary["skipped"] += 1
                    continue
                if summary["processed"] >= args.limit:
                    break
                summary["processed"] += 1
                try:
                    data = s3.get_bytes(activity.file.s3_key)
                    parsed = parse_fit_bytes(data)
                    repo.upsert(
                        activity_id=activity.id,
                        status="parsed",
                        parser_version=PARSER_VERSION,
                        summary=parsed.summary,
                        laps=parsed.laps,
                        sets=parsed.sets,
                        splits=parsed.splits,
                        structure=parsed.structure,
                        series=parsed.series,
                        error=None,
                    )
                    summary["parsed"] += 1
                except Exception as exc:  # noqa: BLE001
                    repo.upsert(
                        activity_id=activity.id,
                        status="failed",
                        parser_version=PARSER_VERSION,
                        summary=None,
                        laps=None,
                        sets=None,
                        splits=None,
                        structure=None,
                        series=None,
                        error=str(exc),
                    )
                    summary["failed"] += 1
                    summary["errors"].append(
                        {"activity_id": activity.id, "error": str(exc)}
                    )
    finally:
        engine.dispose()

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 1 if summary["failed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
