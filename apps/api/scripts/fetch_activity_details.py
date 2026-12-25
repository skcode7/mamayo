"""Completa `activities.coros_detail` con `queryActivitySummary`.

Uso:
    uv run python scripts/fetch_activity_details.py --limit 10
    uv run python scripts/fetch_activity_details.py --force
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import select  # noqa: E402

from app.config import get_settings  # noqa: E402
from app.coros.oauth import CorosOAuthService  # noqa: E402
from app.coros.tokens import CorosTokenManager  # noqa: E402
from app.crypto import TokenCipher  # noqa: E402
from app.db import make_engine, make_session_factory  # noqa: E402
from app.models import Activity  # noqa: E402
from app.sports.base import FitTarget  # noqa: E402
from app.sports.coros import CorosMCPDataSource  # noqa: E402
from app.sports.detail import detail_payload  # noqa: E402
from app.sports.repository import ActivityRepository  # noqa: E402


async def run(limit: int, force: bool) -> dict:
    settings = get_settings()
    engine = make_engine(settings.database_url)
    session_factory = make_session_factory(engine)
    summary = {"processed": 0, "updated": 0, "skipped": 0, "failed": 0, "errors": []}
    oauth = CorosOAuthService(settings)
    try:
        with session_factory() as session:
            manager = CorosTokenManager(
                settings,
                TokenCipher(settings.token_encryption_key),
                oauth,
            )
            source = CorosMCPDataSource(settings, manager, session)
            repo = ActivityRepository(session)
            query = select(Activity).where(Activity.deleted_at.is_(None))
            if not force:
                query = query.where(Activity.coros_detail.is_(None))
            rows = session.scalars(query.order_by(Activity.started_at.desc())).all()
            for activity in rows:
                if not force and activity.coros_detail is not None:
                    summary["skipped"] += 1
                    continue
                if summary["processed"] >= limit:
                    break
                summary["processed"] += 1
                try:
                    text = await source.fetch_activity_detail(
                        FitTarget(activity.external_id, activity.sport_type)
                    )
                    repo.set_coros_detail(activity.id, detail_payload(text))
                    summary["updated"] += 1
                except Exception as exc:  # noqa: BLE001
                    summary["failed"] += 1
                    summary["errors"].append(
                        {"activity_id": activity.id, "error": str(exc)}
                    )
    finally:
        oauth.close()
        engine.dispose()
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    summary = asyncio.run(run(args.limit, args.force))
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 1 if summary["failed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
