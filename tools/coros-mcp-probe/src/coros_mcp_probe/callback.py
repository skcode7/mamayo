from __future__ import annotations

import asyncio
import secrets
from dataclasses import dataclass
from urllib.parse import parse_qs, urlparse


@dataclass(frozen=True)
class CallbackData:
    code: str | None
    state: str | None
    error: str | None
    error_description: str | None


def parse_callback_query(query: str) -> CallbackData:
    params = parse_qs(query, keep_blank_values=True)

    def first(key: str) -> str | None:
        values = params.get(key)
        return values[0] if values else None

    return CallbackData(
        code=first("code"),
        state=first("state"),
        error=first("error"),
        error_description=first("error_description"),
    )


class StateTracker:
    """Registra el state emitido por el SDK y lo compara con el callback."""

    def __init__(self) -> None:
        self.expected: str | None = None

    def remember_from_url(self, url: str) -> None:
        state = parse_callback_query(urlparse(url).query).state
        if state:
            self.expected = state

    def validate(self, state: str | None) -> None:
        if self.expected is None:
            raise RuntimeError("No se registró el state esperado en la URL de autorización.")
        if state is None or not secrets.compare_digest(state, self.expected):
            raise RuntimeError("State inválido en el callback de autorización.")


async def wait_for_callback(
    port: int,
    tracker: StateTracker,
    *,
    timeout: float = 300.0,
) -> tuple[str, str | None]:
    loop = asyncio.get_running_loop()
    result: asyncio.Future[tuple[str, str | None]] = loop.create_future()

    def finish_with_error(message: str) -> str:
        if not result.done():
            result.set_exception(RuntimeError(message))
        return message

    async def handle(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        status = "404 Not Found"
        body = b"No encontrado"
        try:
            request_line = (await reader.readline()).decode("latin-1")
            parts = request_line.split(" ")
            target = parts[1] if len(parts) > 1 else ""
            parsed = urlparse(target)

            if parsed.path != "/callback":
                body = b"Solo se atiende /callback"
                return

            data = parse_callback_query(parsed.query)
            if data.error:
                detail = data.error_description or data.error
                status = "400 Bad Request"
                body = f"Error de autorización: {detail}".encode()
                finish_with_error(body.decode())
                return

            try:
                tracker.validate(data.state)
            except RuntimeError as exc:
                status = "400 Bad Request"
                body = str(exc).encode()
                finish_with_error(str(exc))
                return

            if not data.code:
                status = "400 Bad Request"
                body = b"No se recibio el codigo de autorizacion."
                finish_with_error(body.decode())
                return

            status = "200 OK"
            body = "Autenticación completada. Podés cerrar esta pestaña.".encode()
            if not result.done():
                result.set_result((data.code, data.state))
        finally:
            head = (
                f"HTTP/1.1 {status}\r\n"
                "Content-Type: text/plain; charset=utf-8\r\n"
                f"Content-Length: {len(body)}\r\n"
                "Connection: close\r\n\r\n"
            )
            writer.write(head.encode() + body)
            await writer.drain()
            writer.close()

    server = await asyncio.start_server(handle, "localhost", port)
    async with server:
        return await asyncio.wait_for(result, timeout=timeout)
