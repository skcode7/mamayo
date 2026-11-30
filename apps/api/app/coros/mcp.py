from __future__ import annotations

import json
from datetime import timedelta
from typing import Protocol

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


class McpError(RuntimeError):
    pass


class McpUnauthorized(McpError):
    pass


class McpToolError(McpError):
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
            if status_code_from_exception(exc) == 401:
                raise McpUnauthorized("COROS rechazó el token.") from exc
            raise McpError(f"Fallo al llamar al MCP de COROS: {type(exc).__name__}") from exc


def text_content(raw: dict, *, required: bool = True) -> str:
    blocks = raw.get("content") or []
    texts = [
        decode_json_string(str(block.get("text")))
        for block in blocks
        if isinstance(block, dict) and block.get("type") == "text"
    ]
    text = "\n".join(texts)
    if required and not text:
        raise McpToolError("COROS no devolvió texto en la respuesta MCP.")
    return text


def decode_json_string(value: str) -> str:
    stripped = value.strip()
    if stripped.startswith('"') and stripped.endswith('"'):
        try:
            decoded = json.loads(stripped)
        except ValueError:
            return value
        if isinstance(decoded, str):
            return decoded
    return value


def status_code_from_exception(exc: BaseException) -> int | None:
    response = getattr(exc, "response", None)
    status = getattr(response, "status_code", None)
    if isinstance(status, int):
        return status
    if isinstance(exc, BaseExceptionGroup):
        for child in exc.exceptions:
            status = status_code_from_exception(child)
            if status is not None:
                return status
    return None
