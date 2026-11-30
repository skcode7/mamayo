"""Ejecuta el chequeo del changelog de COROS fuera de la API (cron/Coolify)."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.changelog.service import ChangelogService  # noqa: E402
from app.config import get_settings  # noqa: E402
from app.db import make_engine, make_session_factory  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source",
        action="append",
        help="Limita el chequeo a una fuente por nombre; se puede repetir.",
    )
    args = parser.parse_args()

    settings = get_settings()
    engine = make_engine(settings.database_url)
    session_factory = make_session_factory(engine)
    service: ChangelogService | None = None
    try:
        with session_factory() as session:
            service = ChangelogService(session)
            summary = service.check(names=args.source)
    finally:
        if service is not None:
            service.close()
        engine.dispose()

    print(json.dumps(asdict(summary), ensure_ascii=False, indent=2))
    return 1 if summary.errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
