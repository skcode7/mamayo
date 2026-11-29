from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

from .config import Settings
from .discovery import REGISTRATION_LABELS, REGISTRATION_PRE, discover
from .refresh import refresh
from .session import with_session
from .storage import FileStorage
from .tools import first_line, parse_arguments, raw_payload, tools_payload, write_json


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="coros-mcp-probe",
        description="Sonda OAuth y herramientas del MCP de COROS.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser(
        "discover",
        help="Descubre metadatos OAuth y la vía de registro disponible.",
    )
    subparsers.add_parser(
        "tools",
        help="Inicia sesión si hace falta y lista las herramientas MCP.",
    )

    call = subparsers.add_parser(
        "call",
        help="Invoca una herramienta MCP y guarda la respuesta cruda.",
    )
    call.add_argument("tool", help="Nombre exacto de la herramienta.")
    call.add_argument(
        "args",
        nargs="?",
        default="{}",
        help="Objeto JSON o @archivo.json con los argumentos.",
    )

    subparsers.add_parser(
        "refresh",
        help="Renueva la sesión con el refresh_token guardado.",
    )
    subparsers.add_parser(
        "reset",
        help="Borra la sesión local sin tocar los resultados.",
    )
    return parser


def discover_command(settings: Settings) -> int:
    result = discover(settings)
    print("\n=== Resumen ===")
    for key, value in result.summary().items():
        print(f"{key}: {value}")
    print(f"Vía de registro: {REGISTRATION_LABELS[result.registration]}")

    if result.registration == REGISTRATION_PRE:
        print(
            "Bloqueo: no hay CIMD ni DCR. Solicitá un client_id pre-registrado a COROS."
        )
        return 2
    return 0


def tools_command(settings: Settings) -> int:
    async def action(session) -> int:
        result = await session.list_tools()
        payload = tools_payload(result)
        if not payload:
            raise RuntimeError("El servidor no devolvió herramientas.")
        path = write_json(settings.out_dir / "tools.json", payload)
        print(f"\n{len(payload)} herramientas (detalle en {path}):\n")
        for tool in payload:
            print(f"- {tool.get('name')}: {first_line(tool.get('description'))}")
        return 0

    return asyncio.run(with_session(settings, action))


def call_command(settings: Settings, tool: str, raw_args: str) -> int:
    arguments = parse_arguments(raw_args)

    async def action(session) -> int:
        result = await session.call_tool(tool, arguments)
        payload = raw_payload(result)
        path = write_json(settings.out_dir / f"raw_{tool}.json", payload)
        print(f"isError={result.isError}")
        for block in result.content:
            text = getattr(block, "text", None)
            print(text[:2000] if text else f"[{getattr(block, 'type', 'desconocido')}]")
        print(f"\nRespuesta cruda guardada en {path}")
        return 1 if result.isError else 0

    return asyncio.run(with_session(settings, action))


def reset_command() -> int:
    removed = FileStorage(Path(".mcp_oauth.json")).reset()
    print("Sesión local borrada." if removed else "No había sesión local.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "reset":
        return reset_command()

    try:
        settings = Settings.from_env()
        if args.command == "discover":
            return discover_command(settings)
        if args.command == "tools":
            return tools_command(settings)
        if args.command == "call":
            return call_command(settings, args.tool, args.args)
        if args.command == "refresh":
            return refresh(settings)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 1
