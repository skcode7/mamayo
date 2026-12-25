from __future__ import annotations

from collections.abc import Callable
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
from .base import HealthBatch, HealthDataSource
from .parser import (
    merge_daily,
    parse_daily_health,
    parse_dated_blocks,
    parse_heart_rate_metric,
    parse_recovery,
    parse_sleep_hrv,
    parse_sleep_overview,
    parse_stress,
)


class CorosHealthDataSource(HealthDataSource):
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

    async def fetch_health(self, start_date: date, end_date: date) -> HealthBatch:
        days = (end_date - start_date).days + 1
        batch = HealthBatch(daily={}, timeseries={}, raw={}, warnings=[])

        raw = await self._safe("queryDailyHealthData", {"days": days}, batch)
        if raw is not None:
            daily = parse_daily_health(text_content(raw))
            self._merge(batch.daily, daily)
            if not _has_heart_rate(daily):
                raw = await self._safe(
                    "queryDailyHealthData",
                    {"days": days, "metrics": "heartRate"},
                    batch,
                )
                if raw is not None:
                    self._merge(
                        batch.daily, parse_heart_rate_metric(text_content(raw))
                    )
            if not _has_stress(daily):
                raw = await self._safe(
                    "queryDailyHealthData",
                    {"days": days, "metrics": "stress"},
                    batch,
                )
                if raw is not None:
                    text = text_content(raw)
                    self._merge(batch.daily, parse_stress(text))
                    self._merge(
                        batch.daily,
                        {
                            day: values
                            for day, values in parse_daily_health(text).items()
                            if "stress_avg" in values
                        },
                    )

        for window_start, window_end in _windows(start_date, end_date):
            raw = await self._safe(
                "querySleepOverview",
                _range_args(window_start, window_end),
                batch,
            )
            if raw is not None:
                self._merge(batch.daily, parse_sleep_overview(text_content(raw)))

            raw = await self._safe(
                "querySleepHrv", _range_args(window_start, window_end), batch
            )
            if raw is not None:
                assessment, series = parse_sleep_hrv(text_content(raw))
                self._merge(batch.daily, assessment)
                for day, block in series.items():
                    batch.timeseries[(day, "sleep_hrv")] = {"text": block}

            raw = await self._safe(
                "queryHealthCheckTimeSeries",
                _range_args(window_start, window_end),
                batch,
            )
            if raw is not None:
                text = text_content(raw)
                for day, block in parse_dated_blocks(text).items():
                    batch.timeseries[(day, "health_check")] = {"text": block}

            raw = await self._safe(
                "queryStressTimeSeries",
                _range_args(window_start, window_end),
                batch,
            )
            if raw is not None:
                text = text_content(raw)
                for day, block in parse_dated_blocks(text).items():
                    batch.timeseries[(day, "stress_timeseries")] = {"text": block}

        raw = await self._safe("queryEvoLab", {"section": "recovery"}, batch)
        if raw is not None:
            merge_daily(batch.daily, end_date, parse_recovery(text_content(raw)))

        return batch

    async def _safe(
        self, tool: str, arguments: dict, batch: HealthBatch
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

    @staticmethod
    def _merge(target: dict, parsed: dict) -> None:
        for day, values in parsed.items():
            merge_daily(target, day, values)


def _has_heart_rate(daily: dict) -> bool:
    keys = ("avg_hr", "min_hr", "max_hr", "resting_hr")
    return any(any(key in values for key in keys) for values in daily.values())


def _has_stress(daily: dict) -> bool:
    return any("stress_avg" in values for values in daily.values())


def _windows(start_date: date, end_date: date, size: int = 7):
    current = start_date
    while current <= end_date:
        yield current, min(current + timedelta(days=size - 1), end_date)
        current += timedelta(days=size)


def _range_args(start_date: date, end_date: date) -> dict:
    return {
        "startDate": start_date.strftime("%Y%m%d"),
        "endDate": end_date.strftime("%Y%m%d"),
    }
