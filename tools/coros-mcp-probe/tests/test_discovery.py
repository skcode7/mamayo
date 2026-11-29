from __future__ import annotations

import json

import httpx
import pytest

from coros_mcp_probe.config import Settings
from coros_mcp_probe.discovery import (
    REGISTRATION_CIMD,
    REGISTRATION_DCR,
    REGISTRATION_PRE,
    DiscoveryError,
    authorization_server_urls,
    detect_registration,
    discover,
    parse_resource_metadata_header,
    protected_resource_urls,
)


def settings(tmp_path) -> Settings:
    return Settings(
        mcp_url="https://mcp.coros.com/mcp",
        out_dir=tmp_path / "out",
        state_file=tmp_path / ".mcp_oauth.json",
    )


def test_protected_resource_urls() -> None:
    assert protected_resource_urls("https://mcp.coros.com/mcp") == [
        "https://mcp.coros.com/.well-known/oauth-protected-resource/mcp",
        "https://mcp.coros.com/.well-known/oauth-protected-resource",
    ]


def test_authorization_server_urls() -> None:
    urls = authorization_server_urls("https://auth.coros.com/tenant")
    assert "https://auth.coros.com/.well-known/oauth-authorization-server/tenant" in urls
    assert "https://auth.coros.com/.well-known/openid-configuration/tenant" in urls
    assert "https://auth.coros.com/tenant/.well-known/openid-configuration" in urls


def test_parse_resource_metadata_header() -> None:
    header = 'Bearer resource_metadata="https://mcp.coros.com/.well-known/oauth-protected-resource/mcp"'
    assert (
        parse_resource_metadata_header(header)
        == "https://mcp.coros.com/.well-known/oauth-protected-resource/mcp"
    )
    assert parse_resource_metadata_header("Bearer") is None


@pytest.mark.parametrize(
    ("metadata", "expected"),
    [
        ({"client_id_metadata_document_supported": True}, REGISTRATION_CIMD),
        ({"registration_endpoint": "https://auth/register"}, REGISTRATION_DCR),
        ({}, REGISTRATION_PRE),
    ],
)
def test_detect_registration(metadata: dict, expected: str) -> None:
    assert detect_registration(metadata) == expected


def test_discover_saves_metadata(tmp_path) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.method == "POST":
            return httpx.Response(
                401,
                headers={
                    "WWW-Authenticate": (
                        'Bearer resource_metadata="https://mcp.coros.com/'
                        '.well-known/oauth-protected-resource/mcp"'
                    )
                },
            )
        if request.url.path == "/.well-known/oauth-protected-resource/mcp":
            return httpx.Response(
                200,
                json={
                    "resource": "https://mcp.coros.com/mcp",
                    "authorization_servers": ["https://auth.coros.com"],
                },
            )
        if request.url.host == "auth.coros.com":
            return httpx.Response(
                200,
                json={
                    "issuer": "https://auth.coros.com",
                    "authorization_endpoint": "https://auth.coros.com/authorize",
                    "token_endpoint": "https://auth.coros.com/token",
                    "registration_endpoint": "https://auth.coros.com/register",
                    "code_challenge_methods_supported": ["S256"],
                    "grant_types_supported": ["authorization_code", "refresh_token"],
                },
            )
        return httpx.Response(404)

    transport = httpx.MockTransport(handler)
    with httpx.Client(transport=transport) as client:
        result = discover(settings(tmp_path), client=client, verbose=False)

    assert result.registration == REGISTRATION_DCR
    assert result.summary()["token_endpoint"] == "https://auth.coros.com/token"
    saved = json.loads((tmp_path / "out" / "discovery.json").read_text())
    assert saved["registration"] == REGISTRATION_DCR


def test_discover_rejects_non_401(tmp_path) -> None:
    transport = httpx.MockTransport(lambda request: httpx.Response(200))
    with httpx.Client(transport=transport) as client:
        with pytest.raises(DiscoveryError, match="401"):
            discover(settings(tmp_path), client=client, verbose=False)


def test_discover_rejects_missing_protected_metadata(tmp_path) -> None:
    transport = httpx.MockTransport(
        lambda request: httpx.Response(401, headers={"WWW-Authenticate": "Bearer"})
    )
    with httpx.Client(transport=transport) as client:
        with pytest.raises(DiscoveryError, match="recurso protegido"):
            discover(settings(tmp_path), client=client, verbose=False)
