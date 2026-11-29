from __future__ import annotations

from coros_mcp_probe.refresh import apply_refresh_response, build_refresh_form


def test_refresh_form_includes_resource_and_client() -> None:
    form = build_refresh_form(
        {"refresh_token": "refresh"},
        {"client_id": "client"},
        "https://mcp.coros.com/mcp",
    )

    assert form == {
        "grant_type": "refresh_token",
        "refresh_token": "refresh",
        "client_id": "client",
        "resource": "https://mcp.coros.com/mcp",
    }


def test_refresh_form_omits_resource_when_retrying() -> None:
    form = build_refresh_form(
        {"refresh_token": "refresh"},
        {"client_id": "client"},
        "https://mcp.coros.com/mcp",
        include_resource=False,
    )

    assert "resource" not in form


def test_refresh_form_uses_post_secret_when_configured() -> None:
    form = build_refresh_form(
        {"refresh_token": "refresh"},
        {"client_id": "client", "client_secret": "secret", "token_endpoint_auth_method": "client_secret_post"},
        "https://mcp.coros.com/mcp",
    )

    assert form["client_secret"] == "secret"


def test_refresh_response_detects_rotation() -> None:
    tokens = {"access_token": "old", "refresh_token": "r1"}
    merged, rotated = apply_refresh_response(
        tokens,
        {"access_token": "new", "refresh_token": "r2", "expires_in": 3600},
    )

    assert rotated is True
    assert merged["access_token"] == "new"
    assert merged["refresh_token"] == "r2"


def test_refresh_response_without_new_refresh_token() -> None:
    tokens = {"access_token": "old", "refresh_token": "r1"}
    merged, rotated = apply_refresh_response(tokens, {"access_token": "new"})

    assert rotated is False
    assert merged["refresh_token"] == "r1"
