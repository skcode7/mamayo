from __future__ import annotations

import pytest

from coros_mcp_probe.cli import main


def test_help_lists_documented_commands(capsys) -> None:
    with pytest.raises(SystemExit) as excinfo:
        main(["--help"])

    assert excinfo.value.code == 0
    output = capsys.readouterr().out
    for command in ("discover", "tools", "call", "refresh", "reset"):
        assert command in output


def test_reset_does_not_require_mcp_url(tmp_path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("COROS_MCP_URL", raising=False)

    assert main(["reset"]) == 0
