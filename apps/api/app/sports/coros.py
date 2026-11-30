from __future__ import annotations

import json
import re
from collections.abc import Callable
from datetime import date, timedelta
from typing import Protocol

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from sqlalchemy.orm import Session

from ..config import Settings
from ..coros.tokens import CorosTokenManager
from .base import ActivityBatch, FitTarget, SportsDataSource
from .parser import parse_sport_records

URL_PATTERN = re.compile(r"https?://\S+")


class McpError(RuntimeError):
    pass


class McpUnauthorized(McpError):
    pass


class McpToolError(McpError):
    pass


class FitQuotaExceeded(McpError):
    pass


class McpToolCaller(Protocol):
    async def call(self, name: str, arguments: dict) -> dict: ...


class HttpxMcpToolCaller:
    def __init__(self, url: str, token: str, *, timeout: float = 60.0) -> None:
        self.url = url
        self.token = token
        self.timeout = timeout

    async def call(self, name: str, arguments: dict) -> dict:
        headers = {"Authorization": f"Bearer {self.token}"}
        try:
            async with httpx.AsyncClient(
                headers=headers, timeout=self.timeout, follow_redirects=True
            ) as http_client:
                async with streamable_http_client(
                    self.url, http_client=http_client
                ) as (read, write, _):
                    async with ClientSession(read, write) as session:
                        await session.initialize()
                        result = await session.call_tool(
                            name,
                            arguments,
                            read_timeout_seconds=timedelta(seconds=self.timeout),
                        )
                        return result.model_dump(mode="json")
        except McpError:
            raise
        except Exception as exc:
            if _status_code_from_exception(exc) == 401:
                raise McpUnauthorized("COROS rechazó el token.") from exc
            raise McpError(f"Fallo al llamar al MCP de COROS: {type(exc).__name__}") from exc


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
        text = _text_content(raw)
        parsed = parse_sport_records(text)
        return ActivityBatch(records=parsed.records, skipped=parsed.skipped, raw=raw)

    async def fetch_fit_urls(self, targets: list[FitTarget]) -> dict[FitTarget, str]:
        urls: dict[FitTarget, str] = {}
        for target in targets:
            raw = await self._raw_call(
                "queryActivityFitFileDownloadUrls",
                {"labelId": target.external_id, "sportType": target.sport_type},
            )
            text = _text_content(raw, required=False)
            if raw.get("isError"):
                if _is_quota_error(text):
                    raise FitQuotaExceeded("Se agotó la cuota diaria de FIT de COROS.")
                raise McpToolError("COROS rechazó la descarga del FIT.")
            match = URL_PATTERN.search(text)
            if match:
                urls[target] = match.group(0)
        return urls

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


def _text_content(raw: dict, *, required: bool = True) -> str:
    blocks = raw.get("content") or []
    texts = [
        _decode_json_string(str(block.get("text")))
        for block in blocks
        if isinstance(block, dict) and block.get("type") == "text"
    ]
    text = "\n".join(texts)
    if required and not text:
        raise McpToolError("COROS no devolvió texto en la respuesta MCP.")
    return text


def _decode_json_string(value: str) -> str:
    stripped = value.strip()
    if stripped.startswith('"') and stripped.endswith('"'):
        try:
            decoded = json.loads(stripped)
        except ValueError:
            return value
        if isinstance(decoded, str):
            return decoded
    return value


def _status_code_from_exception(exc: BaseException) -> int | None:
    response = getattr(exc, "response", None)
    status = getattr(response, "status_code", None)
    if isinstance(status, int):
        return status
    if isinstance(exc, BaseExceptionGroup):
        for child in exc.exceptions:
            status = _status_code_from_exception(child)
            if status is not None:
                return status
    return None


def _is_quota_error(text: str) -> bool:
    lowered = text.lower()
    return any(
        marker in lowered
        for marker in ("cuota", "quota", "daily limit", "limit reached", "too many files")
    )
