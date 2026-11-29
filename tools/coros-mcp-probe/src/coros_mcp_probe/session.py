from __future__ import annotations

import webbrowser
from collections.abc import Awaitable, Callable
from typing import TypeVar

import httpx

from .callback import StateTracker, wait_for_callback
from .config import Settings
from .storage import FileStorage

T = TypeVar("T")


async def with_session(
    settings: Settings,
    action: Callable[[object], Awaitable[T]],
) -> T:
    from mcp import ClientSession
    from mcp.client.auth import OAuthClientProvider
    from mcp.client.streamable_http import streamable_http_client
    from mcp.shared.auth import OAuthClientMetadata
    from pydantic import AnyUrl

    tracker = StateTracker()

    async def redirect_handler(url: str) -> None:
        tracker.remember_from_url(url)
        print("\nAbrí esta URL para iniciar sesión en COROS:\n" + url + "\n")
        if not webbrowser.open(url):
            print("No se pudo abrir el navegador; abrí la URL manualmente.")

    async def callback_handler() -> tuple[str, str | None]:
        return await wait_for_callback(settings.callback_port, tracker)

    extra = (
        {"client_metadata_url": settings.client_metadata_url}
        if settings.client_metadata_url
        else {}
    )
    oauth = OAuthClientProvider(
        server_url=settings.mcp_url,
        client_metadata=OAuthClientMetadata(
            client_name="Mamayo COROS probe",
            redirect_uris=[AnyUrl(settings.redirect_uri)],
            grant_types=["authorization_code", "refresh_token"],
            response_types=["code"],
            scope=settings.scope,
        ),
        storage=FileStorage(settings.state_file),
        redirect_handler=redirect_handler,
        callback_handler=callback_handler,
        **extra,
    )

    async with httpx.AsyncClient(auth=oauth, follow_redirects=True, timeout=60) as http_client:
        async with streamable_http_client(
            settings.mcp_url, http_client=http_client
        ) as (read, write, _):
            async with ClientSession(read, write) as session:
                await session.initialize()
                return await action(session)
