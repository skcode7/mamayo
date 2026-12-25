from __future__ import annotations

import re
from collections.abc import Callable
from datetime import date

from sqlalchemy.orm import Session

from ..config import Settings
from ..coros.mcp import (
    HttpxMcpToolCaller,
    McpError,
    McpToolCaller,
    McpToolError,
    McpUnauthorized,
    text_content,
)
from ..coros.tokens import CorosTokenManager
from .base import ActivityBatch, FitTarget, SportsDataSource
from .parser import parse_sport_records

URL_PATTERN = re.compile(r"https?://\S+")


class FitQuotaExceeded(McpError):
    pass


class CorosMCPDataSource(SportsDataSource):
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

    async def fetch_activities(self, start_date: date, end_date: date) -> ActivityBatch:
        raw = await self._call(
            "querySportRecords",
            {
                "startDate": start_date.strftime("%Y%m%d"),
                "endDate": end_date.strftime("%Y%m%d"),
                "limit": 50,
            },
        )
        text = text_content(raw)
        parsed = parse_sport_records(text)
        return ActivityBatch(records=parsed.records, skipped=parsed.skipped, raw=raw)

    async def fetch_fit_urls(self, targets: list[FitTarget]) -> dict[FitTarget, str]:
        urls: dict[FitTarget, str] = {}
        for target in targets:
            raw = await self._raw_call(
                "queryActivityFitFileDownloadUrls",
                {"labelId": target.external_id, "sportType": target.sport_type},
            )
            text = text_content(raw, required=False)
            if raw.get("isError"):
                if _is_quota_error(text):
                    raise FitQuotaExceeded("Se agotó la cuota diaria de FIT de COROS.")
                raise McpToolError("COROS rechazó la descarga del FIT.")
            match = URL_PATTERN.search(text)
            if match:
                urls[target] = match.group(0)
        return urls

    async def fetch_user_info(self) -> str:
        raw = await self._call("queryUserInfo", {})
        return text_content(raw)

    async def fetch_fitness_assessment(self) -> str:
        raw = await self._call("queryEvoLab", {"section": "overview"})
        return text_content(raw)

    async def fetch_activity_detail(self, target: FitTarget) -> str:
        raw = await self._call(
            "queryActivitySummary",
            {"labelId": target.external_id, "sportType": target.sport_type},
        )
        return text_content(raw)

    async def _call(self, name: str, arguments: dict) -> dict:
        raw = await self._raw_call(name, arguments)
        if raw.get("isError"):
            raise McpToolError(f"COROS devolvió error en {name}.")
        return raw

    async def _raw_call(self, name: str, arguments: dict) -> dict:
        token = self.token_manager.ensure_valid_token(self.session)
        try:
            return await self._call_with(token, name, arguments)
        except McpUnauthorized:
            token = self.token_manager.refresh_now(self.session)
            return await self._call_with(token, name, arguments)

    async def _call_with(self, token: str, name: str, arguments: dict) -> dict:
        caller = self.caller_factory(token)
        return await caller.call(name, arguments)


def _is_quota_error(text: str) -> bool:
    lowered = text.lower()
    return any(
        marker in lowered
        for marker in ("cuota", "quota", "daily limit", "limit reached", "too many files")
    )
