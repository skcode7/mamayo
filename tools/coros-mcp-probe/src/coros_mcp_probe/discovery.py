from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

import httpx

from .config import Settings

HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json, text/event-stream",
}
INIT_BODY = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2025-06-18",
        "capabilities": {},
        "clientInfo": {"name": "coros-mcp-probe", "version": "0.1"},
    },
}

REGISTRATION_CIMD = "cimd"
REGISTRATION_DCR = "dcr"
REGISTRATION_PRE = "pre_registration"

REGISTRATION_LABELS = {
    REGISTRATION_CIMD: "CIMD (URL de metadatos)",
    REGISTRATION_DCR: "DCR (registro dinámico)",
    REGISTRATION_PRE: "pre-registro (client_id provisto por COROS)",
}


class DiscoveryError(RuntimeError):
    """El servidor no publica los metadatos OAuth esperados."""


@dataclass(frozen=True)
class DiscoveryResult:
    protected_resource: dict
    authorization_server: dict
    registration: str

    def summary(self) -> dict:
        keys = (
            "issuer",
            "authorization_endpoint",
            "token_endpoint",
            "registration_endpoint",
            "code_challenge_methods_supported",
            "grant_types_supported",
            "scopes_supported",
            "token_endpoint_auth_methods_supported",
            "client_id_metadata_document_supported",
        )
        return {key: self.authorization_server.get(key) for key in keys}

    def save(self, out_dir: Path) -> Path:
        out_dir.mkdir(parents=True, exist_ok=True)
        path = out_dir / "discovery.json"
        path.write_text(
            json.dumps(
                {
                    "protected_resource": self.protected_resource,
                    "authorization_server": self.authorization_server,
                    "registration": self.registration,
                },
                indent=2,
                ensure_ascii=False,
            )
        )
        return path


def protected_resource_urls(mcp_url: str) -> list[str]:
    parsed = urlparse(mcp_url)
    origin = f"{parsed.scheme}://{parsed.netloc}"
    path = parsed.path.rstrip("/")
    candidates = [
        f"{origin}/.well-known/oauth-protected-resource{path}",
        f"{origin}/.well-known/oauth-protected-resource",
    ]
    return list(dict.fromkeys(candidates))


def authorization_server_urls(issuer: str) -> list[str]:
    parsed = urlparse(issuer)
    origin = f"{parsed.scheme}://{parsed.netloc}"
    path = parsed.path.rstrip("/")
    candidates = [
        f"{origin}/.well-known/oauth-authorization-server{path}",
        f"{origin}/.well-known/openid-configuration{path}",
    ]
    if path:
        candidates.append(f"{issuer.rstrip('/')}/.well-known/openid-configuration")
    return list(dict.fromkeys(candidates))


def parse_resource_metadata_header(header: str) -> str | None:
    match = re.search(r'resource_metadata="([^"]+)"', header)
    return match.group(1) if match else None


def detect_registration(authorization_server: dict) -> str:
    if authorization_server.get("client_id_metadata_document_supported"):
        return REGISTRATION_CIMD
    if authorization_server.get("registration_endpoint"):
        return REGISTRATION_DCR
    return REGISTRATION_PRE


def _first_json(client: httpx.Client, urls: list[str]) -> dict | None:
    for url in urls:
        try:
            response = client.get(url)
        except httpx.HTTPError:
            continue
        if response.status_code == 200:
            try:
                payload = response.json()
            except ValueError:
                continue
            if isinstance(payload, dict):
                return payload
    return None


def discover(
    settings: Settings,
    *,
    client: httpx.Client | None = None,
    verbose: bool = True,
) -> DiscoveryResult:
    def say(message: str) -> None:
        if verbose:
            print(message)

    owns_client = client is None
    http = client or httpx.Client(follow_redirects=True, timeout=20)
    try:
        response = http.post(settings.mcp_url, headers=HEADERS, json=INIT_BODY)
        say(f"1) Petición sin autenticar: HTTP {response.status_code}")
        if response.status_code != 401:
            raise DiscoveryError(
                "Se esperaba HTTP 401. Revisá la URL del MCP o la región de la cuenta."
            )

        www_header = response.headers.get("www-authenticate", "")
        say(f"2) WWW-Authenticate: {www_header or '(ausente)'}")

        candidates: list[str] = []
        metadata_url = parse_resource_metadata_header(www_header)
        if metadata_url:
            candidates.append(metadata_url)
        candidates.extend(protected_resource_urls(settings.mcp_url))
        candidates = list(dict.fromkeys(candidates))

        protected = _first_json(http, candidates)
        if not protected:
            raise DiscoveryError(
                "No se encontraron metadatos del recurso protegido (RFC 9728)."
            )

        issuers = protected.get("authorization_servers") or []
        if not issuers:
            raise DiscoveryError("Los metadatos no listan authorization_servers.")
        issuer = str(issuers[0])

        say(f"3) Servidor de autorización: {issuer}")
        authorization = _first_json(http, authorization_server_urls(issuer))
        if not authorization:
            raise DiscoveryError(
                "No se encontraron metadatos del servidor de autorización (RFC 8414/OIDC)."
            )

        result = DiscoveryResult(
            protected_resource=protected,
            authorization_server=authorization,
            registration=detect_registration(authorization),
        )
        path = result.save(settings.out_dir)
        say(f"4) Metadatos guardados en {path}")
        return result
    finally:
        if owns_client:
            http.close()
