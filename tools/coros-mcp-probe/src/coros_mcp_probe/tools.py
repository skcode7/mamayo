from __future__ import annotations

import json
from pathlib import Path


def parse_arguments(raw: str) -> dict:
    if raw.startswith("@"):
        try:
            raw = Path(raw[1:]).read_text()
        except OSError as exc:
            raise ValueError(f"No se pudo leer el archivo de argumentos: {exc}") from exc
    try:
        value = json.loads(raw or "{}")
    except json.JSONDecodeError as exc:
        raise ValueError(f"Argumentos JSON inválidos: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError("Los argumentos deben ser un objeto JSON.")
    return value


def tools_payload(result) -> list[dict]:
    return [tool.model_dump(mode="json") for tool in result.tools]


def raw_payload(result) -> dict:
    payload = result.model_dump(mode="json")
    if not isinstance(payload, dict):
        raise ValueError("La respuesta de la herramienta no es un objeto.")
    return payload


def first_line(text: str | None) -> str:
    return (text or "").strip().splitlines()[0] if (text or "").strip() else ""


def write_json(path: Path, value) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False))
    return path
