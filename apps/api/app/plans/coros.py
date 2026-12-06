from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from datetime import date, timedelta

from sqlalchemy.orm import Session

from ..config import Settings
from ..coros.mcp import (
    HttpxMcpToolCaller,
    McpError,
    McpToolCaller,
    McpUnauthorized,
    text_content,
)
from ..coros.tokens import CorosTokenManager
from .base import PlanBatch, PlanDataSource, ScheduleRecord
from .parser import (
    parse_course_json,
    parse_plan_details,
    parse_plan_library,
    parse_schedule,
)

SUPPORTED_WORKOUT_SPORTS = (1, 2, 5)


class CorosPlanDataSource(PlanDataSource):
    def __init__(
        self,
        settings: Settings,
        token_manager: CorosTokenManager,
        session: Session,
        *,
        caller_factory: Callable[[str], McpToolCaller] | None = None,
    ) -> None:
        self.settings = settings
        self.token_manager = token_manager
        self.session = session
        self.caller_factory = caller_factory or (
            lambda token: HttpxMcpToolCaller(settings.coros_mcp_url, token)
        )

    async def fetch_plans(self, start_date: date, end_date: date) -> PlanBatch:
        batch = PlanBatch(plans=[], sessions=[], details=[], raw={}, warnings=[])

        raw = await self._safe(
            "queryTrainingPlanLibrary", {"statusList": [0, 1, 2]}, batch
        )
        if raw is not None:
            batch.plans = parse_plan_library(text_content(raw))

        raw = await self._safe(
            "queryTrainingSchedule",
            {
                "startDate": start_date.strftime("%Y%m%d"),
                "endDate": end_date.strftime("%Y%m%d"),
            },
            batch,
        )
        if raw is not None:
            batch.sessions = parse_schedule(text_content(raw))
            batch.sessions = await self._standalone_details(batch.sessions, batch)

        for plan in batch.plans:
            if plan.status.lower() != "in progress":
                continue
            detail_start = max(plan.start_date or start_date, start_date)
            detail_end = min(plan.end_date or end_date, end_date)
            if detail_start > detail_end:
                continue
            for window_start, window_end in _windows(detail_start, detail_end, 28):
                raw = await self._safe(
                    "queryTrainingPlanDetails",
                    {
                        "planId": plan.external_id,
                        "startDay": window_start.strftime("%Y%m%d"),
                        "endDay": window_end.strftime("%Y%m%d"),
                    },
                    batch,
                )
                if raw is None:
                    continue
                detail = parse_plan_details(text_content(raw))
                if detail is not None:
                    batch.details.append(detail)

        return batch

    async def _standalone_details(
        self, sessions: list[ScheduleRecord], batch: PlanBatch
    ) -> list[ScheduleRecord]:
        enriched: list[ScheduleRecord] = []
        for session in sessions:
            if session.plan_external_id is not None or session.id_in_plan is None:
                enriched.append(session)
                continue
            raw = await self._safe(
                "queryScheduledWorkoutDetails",
                {
                    "date": session.date.strftime("%Y%m%d"),
                    "idInPlan": str(session.id_in_plan),
                },
                batch,
            )
            structure = parse_course_json(text_content(raw)) if raw is not None else None
            if (
                structure is None
                or structure.get("sportType") not in SUPPORTED_WORKOUT_SPORTS
            ):
                enriched.append(session)
                continue
            enriched.append(
                replace(
                    session,
                    sport_type=structure.get("sportType"),
                    structure=structure,
                )
            )
        return enriched

    async def _safe(
        self, tool: str, arguments: dict, batch: PlanBatch
    ) -> dict | None:
        try:
            raw = await self._call(tool, arguments)
        except McpError:
            batch.warnings.append(f"{tool}: error de MCP")
            return None
        batch.raw.setdefault(tool, []).append(raw)
        if raw.get("isError"):
            batch.warnings.append(f"{tool}: COROS devolvió error")
            return None
        return raw

    async def _call(self, name: str, arguments: dict) -> dict:
        token = self.token_manager.ensure_valid_token(self.session)
        try:
            return await self._call_with(token, name, arguments)
        except McpUnauthorized:
            token = self.token_manager.refresh_now(self.session)
            return await self._call_with(token, name, arguments)

    async def _call_with(self, token: str, name: str, arguments: dict) -> dict:
        return await self.caller_factory(token).call(name, arguments)


def _windows(start_date: date, end_date: date, size: int):
    current = start_date
    while current <= end_date:
        yield current, min(current + timedelta(days=size - 1), end_date)
        current += timedelta(days=size)
