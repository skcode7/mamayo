from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from coros_mcp_probe.tools import first_line, parse_arguments, tools_payload, write_json


def test_parse_arguments_json() -> None:
    assert parse_arguments('{"days": 7}') == {"days": 7}


def test_parse_arguments_from_file(tmp_path) -> None:
    path = tmp_path / "args.json"
    path.write_text('{"limit": 1}')
    assert parse_arguments(f"@{path}") == {"limit": 1}


@pytest.mark.parametrize("raw", ["[]", "no-json"])
def test_parse_arguments_rejects_invalid(raw: str) -> None:
    with pytest.raises(ValueError):
        parse_arguments(raw)


def test_tools_payload_serializes_schemas() -> None:
    result = SimpleNamespace(
        tools=[
            SimpleNamespace(
                model_dump=lambda mode: {
                    "name": "get_activities",
                    "description": "Lista actividades\nMás detalle",
                    "inputSchema": {"type": "object"},
                }
            )
        ]
    )

    payload = tools_payload(result)

    assert payload[0]["name"] == "get_activities"
    assert first_line(payload[0]["description"]) == "Lista actividades"


def test_first_line_handles_empty() -> None:
    assert first_line(None) == ""
    assert first_line("  \n ") == ""


def test_write_json_creates_parent(tmp_path) -> None:
    path = tmp_path / "out" / "raw.json"
    write_json(path, {"ok": True})
    assert json.loads(path.read_text()) == {"ok": True}
