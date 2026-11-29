from __future__ import annotations

import asyncio
import stat

from mcp.shared.auth import OAuthClientInformationFull, OAuthToken

from coros_mcp_probe.storage import FileStorage


def test_tokens_are_saved_with_restricted_permissions(tmp_path) -> None:
    path = tmp_path / "session.json"
    storage = FileStorage(path)
    token = OAuthToken(
        access_token="access",
        refresh_token="refresh",
        expires_in=3600,
    )

    asyncio.run(storage.set_tokens(token))

    assert path.exists()
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    loaded = asyncio.run(storage.get_tokens())
    assert loaded is not None
    assert loaded.access_token == "access"
    assert loaded.refresh_token == "refresh"


def test_client_info_round_trip(tmp_path) -> None:
    storage = FileStorage(tmp_path / "session.json")
    client = OAuthClientInformationFull(
        client_id="client",
        client_secret="secret",
        redirect_uris=["http://localhost:3030/callback"],
    )

    asyncio.run(storage.set_client_info(client))

    loaded = asyncio.run(storage.get_client_info())
    assert loaded is not None
    assert loaded.client_id == "client"


def test_reset_removes_session_but_keeps_results(tmp_path) -> None:
    storage = FileStorage(tmp_path / "session.json")
    asyncio.run(storage.set_tokens(OAuthToken(access_token="access")))
    output = tmp_path / "out" / "tools.json"
    output.parent.mkdir()
    output.write_text("[]")

    assert storage.reset() is True
    assert not storage.exists
    assert output.exists()
    assert storage.reset() is False
