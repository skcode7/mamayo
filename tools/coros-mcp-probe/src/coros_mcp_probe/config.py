from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    """Configuración de la sonda, cargada desde variables de entorno."""

    mcp_url: str
    callback_port: int = 3030
    scope: str | None = None
    client_metadata_url: str | None = None
    state_file: Path = field(default_factory=lambda: Path(".mcp_oauth.json"))
    out_dir: Path = field(default_factory=lambda: Path("out"))

    @property
    def redirect_uri(self) -> str:
        return f"http://localhost:{self.callback_port}/callback"

    @classmethod
    def from_env(cls, env: dict[str, str] | None = None) -> Settings:
        values = os.environ if env is None else env
        mcp_url = (values.get("COROS_MCP_URL") or "").strip()
        if not mcp_url:
            raise ValueError("Define COROS_MCP_URL con la URL del MCP de tu región.")

        raw_port = (values.get("CALLBACK_PORT") or "3030").strip()
        try:
            callback_port = int(raw_port)
        except ValueError as exc:
            raise ValueError("CALLBACK_PORT debe ser un número entero.") from exc

        scope = (values.get("COROS_SCOPE") or "").strip() or None
        metadata_url = (values.get("COROS_CLIENT_METADATA_URL") or "").strip() or None

        return cls(
            mcp_url=mcp_url,
            callback_port=callback_port,
            scope=scope,
            client_metadata_url=metadata_url,
        )
