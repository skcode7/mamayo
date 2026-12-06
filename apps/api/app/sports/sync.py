from __future__ import annotations

import asyncio
import logging
from datetime import date, timedelta

import httpx
from sqlalchemy.orm import Session

from ..config import Settings
from ..coros.tokens import CorosNotConnectedError
from ..models import Activity, SyncRun
from ..storage.s3 import S3Storage, fit_key
from .base import FitTarget, SportsDataSource
from .coros import FitQuotaExceeded, McpError
from .detail import detail_payload
from .fit_metrics import PARSER_VERSION, parse_fit_bytes
from .repository import (
    ActivityFileRepository,
    ActivityRepository,
    FitMetricsRepository,
    RawPayloadRepository,
    SyncRunRepository,
)

logger = logging.getLogger(__name__)

MAX_FIT_PER_SYNC = 50
MAX_DETAIL_PER_SYNC = 10

SCOPE_LABELS = {
    "activities": "actividades",
    "health": "salud",
    "plans": "planes",
}

COROS_NOT_CONNECTED_MESSAGE = "COROS no está conectado. Vuelve a conectar la integración."
MCP_UNAVAILABLE_MESSAGE = "No se pudo consultar COROS. Intenta de nuevo en unos minutos."


class SyncError(RuntimeError):
    def __init__(
        self,
        message: str,
        *,
        status_code: int,
        code: str = "sync_failed",
        run_message: str | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.run_message = run_message or message


def classify_sync_error(exc: Exception, *, scope: str) -> SyncError:
    if isinstance(exc, CorosNotConnectedError):
        return SyncError(
            COROS_NOT_CONNECTED_MESSAGE,
            status_code=409,
            code="coros_not_connected",
            run_message="COROS no está conectado.",
        )
    if isinstance(exc, McpError):
        return SyncError(
            MCP_UNAVAILABLE_MESSAGE,
            status_code=502,
            code="coros_unavailable",
            run_message="Fallo del MCP de COROS.",
        )
    logger.exception(
        "Fallo inesperado durante la sincronización de %s.",
        SCOPE_LABELS.get(scope, scope),
    )
    label = SCOPE_LABELS.get(scope, scope)
    return SyncError(
        f"Fallo inesperado durante la sincronización de {label}. Intenta de nuevo.",
        status_code=500,
        code="sync_failed",
        run_message=f"Fallo inesperado durante la sincronización de {label}.",
    )


class SyncService:
    def __init__(
        self,
        session: Session,
        settings: Settings,
        data_source: SportsDataSource,
        s3: S3Storage,
        *,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        self.session = session
        self.settings = settings
        self.data_source = data_source
        self.s3 = s3
        self.http_client = http_client

    async def sync_activities(self, *, days: int, include_fit: bool = True) -> SyncRun:
        runs = SyncRunRepository(self.session)
        run = runs.start(scope="activities", days=days)
        try:
            return await self._run_sync(run, days=days, include_fit=include_fit)
        except SyncError:
            raise
        except Exception as exc:
            error = classify_sync_error(exc, scope="activities")
            runs.fail(run, error.run_message)
            raise error from exc

    async def _run_sync(
        self, run: SyncRun, *, days: int, include_fit: bool
    ) -> SyncRun:
        runs = SyncRunRepository(self.session)
        end_date = date.today()
        start_date = end_date - timedelta(days=days - 1)

        batch = await self.data_source.fetch_activities(start_date, end_date)
        raw = RawPayloadRepository(self.session).create(
            tool_name="querySportRecords",
            scope="activities",
            payload=batch.raw,
            sync_run_id=run.id,
        )

        activities: list[Activity] = []
        created = 0
        updated = 0
        repo = ActivityRepository(self.session)
        for record in batch.records:
            activity, is_new = repo.upsert(record, raw_payload_id=raw.id)
            activities.append(activity)
            if is_new:
                created += 1
            else:
                updated += 1

        files_downloaded = files_skipped = files_failed = 0
        warnings: list[str] = []
        if include_fit:
            files_downloaded, files_skipped, files_failed = await self._sync_fits(
                activities, warnings
            )
        elif not self.s3.enabled:
            warnings.append(self._s3_unavailable_warning())
        else:
            warnings.append("Descarga de FIT omitida por solicitud.")

        await self._sync_details(activities, warnings)

        return runs.finish(
            run,
            found=len(batch.records),
            created=created,
            updated=updated,
            skipped=batch.skipped,
            files_downloaded=files_downloaded,
            files_skipped=files_skipped,
            files_failed=files_failed,
            warnings=warnings,
        )

    def _s3_unavailable_warning(self) -> str:
        reason = getattr(self.s3, "unavailable_reason", "") or "S3 no configurado."
        return f"{reason} FIT omitido."

    async def _sync_fits(
        self, activities: list[Activity], warnings: list[str]
    ) -> tuple[int, int, int]:
        if not self.s3.enabled:
            warnings.append(self._s3_unavailable_warning())
            return 0, 0, 0

        try:
            await asyncio.to_thread(self.s3.ensure_bucket)
        except Exception:
            warnings.append("No se pudo verificar el bucket S3; FIT omitido.")
            return 0, 0, 0

        files = ActivityFileRepository(self.session)
        metrics = FitMetricsRepository(self.session)
        targets: list[FitTarget] = []
        skipped = 0
        for activity in activities:
            existing = files.get_for_activity(activity.id)
            if existing is not None:
                if await asyncio.to_thread(self.s3.exists, existing.s3_key):
                    current = metrics.get(activity.id)
                    if (
                        current is not None
                        and current.status == "parsed"
                        and current.parser_version >= PARSER_VERSION
                    ):
                        skipped += 1
                        continue
                    try:
                        data = await asyncio.to_thread(
                            self.s3.get_bytes, existing.s3_key
                        )
                        await self._parse_fit_metrics(
                            metrics, activity, data, warnings
                        )
                        skipped += 1
                        continue
                    except Exception:
                        warnings.append(
                            "No se pudo releer el FIT de "
                            f"{activity.external_id}; se reintenta la descarga."
                        )
                        files.delete_for_activity(activity.id)
                else:
                    files.delete_for_activity(activity.id)
            targets.append(FitTarget(activity.external_id, activity.sport_type))

        if len(targets) > MAX_FIT_PER_SYNC:
            warnings.append(
                f"Se procesan {MAX_FIT_PER_SYNC} FIT de {len(targets)} por la cuota diaria."
            )
            targets = targets[:MAX_FIT_PER_SYNC]

        if not targets:
            return 0, skipped, 0

        try:
            urls = await self.data_source.fetch_fit_urls(targets)
        except FitQuotaExceeded:
            warnings.append("Cuota diaria de FIT agotada; se reintenta en otra sincronización.")
            return 0, skipped, len(targets)
        except McpError:
            warnings.append("No se pudieron obtener las URLs de FIT.")
            return 0, skipped, len(targets)

        downloaded = 0
        failed = 0
        by_key = {
            FitTarget(activity.external_id, activity.sport_type): activity
            for activity in activities
        }
        for target in targets:
            url = urls.get(target)
            if not url:
                continue
            activity = by_key.get(target)
            if activity is None:
                continue
            key = fit_key(target.sport_type, target.external_id)
            try:
                data = await self._download(url)
                size, sha256 = await asyncio.to_thread(
                    self.s3.put_bytes, key, data, "application/octet-stream"
                )
                files.upsert(
                    activity_id=activity.id,
                    s3_key=key,
                    size_bytes=size,
                    sha256=sha256,
                    content_type="application/octet-stream",
                )
                downloaded += 1
                await self._parse_fit_metrics(metrics, activity, data, warnings)
            except Exception:
                failed += 1
                warnings.append(f"No se pudo guardar el FIT de {target.external_id}.")

        return downloaded, skipped, failed

    async def _parse_fit_metrics(
        self,
        metrics: FitMetricsRepository,
        activity: Activity,
        data: bytes,
        warnings: list[str],
    ) -> None:
        try:
            parsed = await asyncio.to_thread(parse_fit_bytes, data)
            metrics.upsert(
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
        except Exception as exc:
            metrics.upsert(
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
            warnings.append(
                f"No se pudieron parsear las métricas FIT de {activity.external_id}."
            )

    async def _sync_details(
        self, activities: list[Activity], warnings: list[str]
    ) -> int:
        pending = [
            activity
            for activity in activities
            if activity.deleted_at is None and not activity.coros_detail
        ]
        if not pending:
            return 0
        if len(pending) > MAX_DETAIL_PER_SYNC:
            warnings.append(
                f"Se consulta el detalle de {MAX_DETAIL_PER_SYNC} de "
                f"{len(pending)} actividades; el resto queda para el backfill."
            )
            pending = pending[:MAX_DETAIL_PER_SYNC]
        repo = ActivityRepository(self.session)
        updated = 0
        for activity in pending:
            try:
                text = await self.data_source.fetch_activity_detail(
                    FitTarget(activity.external_id, activity.sport_type)
                )
                repo.set_coros_detail(activity.id, detail_payload(text))
                updated += 1
            except Exception:
                warnings.append(
                    f"No se pudo obtener el detalle de COROS de "
                    f"{activity.external_id}."
                )
        return updated

    async def _download(self, url: str) -> bytes:
        if self.http_client is not None:
            response = await self.http_client.get(url)
            response.raise_for_status()
            return response.content
        async with httpx.AsyncClient(follow_redirects=True, timeout=60) as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.content
