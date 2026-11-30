from __future__ import annotations

import asyncio
from datetime import date, timedelta

import httpx
from sqlalchemy.orm import Session

from ..config import Settings
from ..coros.tokens import CorosNotConnectedError
from ..models import Activity, SyncRun
from ..storage.s3 import S3Storage, fit_key
from .base import FitTarget, SportsDataSource
from .coros import FitQuotaExceeded, McpError
from .repository import (
    ActivityFileRepository,
    ActivityRepository,
    RawPayloadRepository,
    SyncRunRepository,
)

MAX_FIT_PER_SYNC = 50


class SyncError(RuntimeError):
    def __init__(self, message: str, *, status_code: int) -> None:
        super().__init__(message)
        self.status_code = status_code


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
        except CorosNotConnectedError as exc:
            runs.fail(run, "COROS no está conectado.")
            raise SyncError("COROS no está conectado.", status_code=409) from exc
        except McpError as exc:
            runs.fail(run, "Fallo del MCP de COROS.")
            raise SyncError("Fallo del MCP de COROS.", status_code=502) from exc
        except Exception as exc:
            runs.fail(run, "Fallo inesperado durante la sincronización.")
            raise SyncError(
                "Fallo inesperado durante la sincronización.", status_code=502
            ) from exc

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
            warnings.append("S3 no configurado; FIT omitido.")
        else:
            warnings.append("Descarga de FIT omitida por solicitud.")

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

    async def _sync_fits(
        self, activities: list[Activity], warnings: list[str]
    ) -> tuple[int, int, int]:
        if not self.s3.enabled:
            warnings.append("S3 no configurado; FIT omitido.")
            return 0, 0, 0

        try:
            await asyncio.to_thread(self.s3.ensure_bucket)
        except Exception:
            warnings.append("No se pudo verificar el bucket S3; FIT omitido.")
            return 0, 0, 0

        files = ActivityFileRepository(self.session)
        targets: list[FitTarget] = []
        skipped = 0
        for activity in activities:
            existing = files.get_for_activity(activity.id)
            if existing is not None:
                if await asyncio.to_thread(self.s3.exists, existing.s3_key):
                    skipped += 1
                    continue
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
            except Exception:
                failed += 1
                warnings.append(f"No se pudo guardar el FIT de {target.external_id}.")

        return downloaded, skipped, failed

    async def _download(self, url: str) -> bytes:
        if self.http_client is not None:
            response = await self.http_client.get(url)
            response.raise_for_status()
            return response.content
        async with httpx.AsyncClient(follow_redirects=True, timeout=60) as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.content
