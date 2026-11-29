from __future__ import annotations

import base64
import hashlib
import re
import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta
from urllib.parse import urlencode, urlparse

import httpx

from ..config import Settings
from ..time import utcnow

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
        "clientInfo": {"name": "mamayo-api", "version": "0.1"},
    },
}


class CorosOAuthError(RuntimeError):
    """Error de OAuth con un mensaje seguro para el cliente."""


class DiscoveryError(CorosOAuthError):
    pass


class RegistrationUnavailableError(CorosOAuthError):
    pass


class TokenExchangeError(CorosOAuthError):
    pass


@dataclass(frozen=True)
class Discovery:
    protected_resource: dict
    authorization_server: dict

    @property
    def issuer(self) -> str:
        return str(self.authorization_server.get("issuer") or "")

    @property
    def authorization_endpoint(self) -> str:
        return str(self.authorization_server.get("authorization_endpoint") or "")

    @property
    def token_endpoint(self) -> str:
        return str(self.authorization_server.get("token_endpoint") or "")

    @property
    def registration_endpoint(self) -> str | None:
        value = self.authorization_server.get("registration_endpoint")
        return str(value) if value else None


@dataclass(frozen=True)
class ClientRegistration:
    client_id: str
    client_secret: str | None
    token_endpoint_auth_method: str | None


@dataclass(frozen=True)
class TokenSet:
    access_token: str
    refresh_token: str | None
    token_type: str
    scope: str | None
    expires_at: datetime
    raw: dict


def generate_state() -> str:
    return secrets.token_urlsafe(32)


def generate_verifier() -> str:
    return secrets.token_urlsafe(64)


def code_challenge(verifier: str) -> str:
    digest = hashlib.sha256(verifier.encode()).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode()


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


def resource_metadata_url(header: str) -> str | None:
    match = re.search(r'resource_metadata="([^"]+)"', header)
    return match.group(1) if match else None


class CorosOAuthService:
    def __init__(
        self,
        settings: Settings,
        *,
        client: httpx.Client | None = None,
        timeout: float = 20.0,
    ) -> None:
        self.settings = settings
        self._client = client or httpx.Client(follow_redirects=True, timeout=timeout)
        self._owns_client = client is None

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def __enter__(self) -> CorosOAuthService:
        return self

    def __exit__(self, *args) -> None:
        self.close()

    def discover(self) -> Discovery:
        response = self._client.post(
            self.settings.coros_mcp_url, headers=HEADERS, json=INIT_BODY
        )
        if response.status_code != 401:
            raise DiscoveryError(
                "COROS no respondió 401. Revisá la URL del MCP o la región."
            )

        candidates: list[str] = []
        from_header = resource_metadata_url(
            response.headers.get("www-authenticate", "")
        )
        if from_header:
            candidates.append(from_header)
        candidates.extend(protected_resource_urls(self.settings.coros_mcp_url))
        protected = self._first_json(list(dict.fromkeys(candidates)))
        if protected is None:
            raise DiscoveryError("No se encontraron metadatos del recurso protegido.")

        issuers = protected.get("authorization_servers") or []
        if not issuers:
            raise DiscoveryError("Los metadatos no listan authorization_servers.")
        issuer = str(issuers[0])
        authorization = self._first_json(authorization_server_urls(issuer))
        if authorization is None:
            raise DiscoveryError(
                "No se encontraron metadatos del servidor de autorización."
            )
        return Discovery(protected, authorization)

    def register_client(self, callback_url: str) -> ClientRegistration:
        discovery = self.discover()
        if not discovery.registration_endpoint:
            raise RegistrationUnavailableError(
                "COROS no ofrece DCR. Se requiere un client_id pre-registrado."
            )
        response = self._client.post(
            discovery.registration_endpoint,
            json={
                "client_name": "Mamayo",
                "redirect_uris": [callback_url],
                "grant_types": ["authorization_code", "refresh_token"],
                "response_types": ["code"],
                "token_endpoint_auth_method": "none",
            },
        )
        if response.status_code not in (200, 201):
            raise RegistrationUnavailableError(
                f"COROS rechazó el registro DCR (HTTP {response.status_code})."
            )
        try:
            body = response.json()
        except ValueError as exc:
            raise RegistrationUnavailableError("El registro DCR no devolvió JSON.") from exc
        client_id = body.get("client_id")
        if not client_id:
            raise RegistrationUnavailableError("El registro DCR no devolvió client_id.")
        return ClientRegistration(
            client_id=str(client_id),
            client_secret=body.get("client_secret"),
            token_endpoint_auth_method=body.get("token_endpoint_auth_method"),
        )

    def authorization_url(
        self,
        discovery: Discovery,
        registration: ClientRegistration,
        *,
        state: str,
        verifier: str,
        callback_url: str,
    ) -> str:
        if not discovery.authorization_endpoint:
            raise DiscoveryError("Los metadatos no incluyen authorization_endpoint.")
        params = {
            "response_type": "code",
            "client_id": registration.client_id,
            "redirect_uri": callback_url,
            "state": state,
            "code_challenge": code_challenge(verifier),
            "code_challenge_method": "S256",
            "resource": self.settings.coros_mcp_url,
            "scope": self.settings.coros_scope,
        }
        return f"{discovery.authorization_endpoint}?{urlencode(params)}"

    def exchange_code(
        self,
        discovery: Discovery,
        registration: ClientRegistration,
        *,
        code: str,
        verifier: str,
        callback_url: str,
    ) -> TokenSet:
        form = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": callback_url,
            "client_id": registration.client_id,
            "code_verifier": verifier,
            "resource": self.settings.coros_mcp_url,
        }
        return self._token_request(
            discovery.token_endpoint, form, registration, endpoint_name="token_endpoint"
        )

    def refresh(
        self,
        discovery: Discovery,
        registration: ClientRegistration,
        *,
        refresh_token: str,
    ) -> TokenSet:
        form = {
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
            "client_id": registration.client_id,
            "resource": self.settings.coros_mcp_url,
        }
        try:
            return self._token_request(
                discovery.token_endpoint, form, registration, endpoint_name="token_endpoint"
            )
        except TokenExchangeError as exc:
            if "invalid_target" not in str(exc):
                raise
            form.pop("resource", None)
            return self._token_request(
                discovery.token_endpoint, form, registration, endpoint_name="token_endpoint"
            )

    def account_label(self, discovery: Discovery) -> str:
        return urlparse(discovery.issuer).hostname or "COROS"

    def _token_request(
        self,
        endpoint: str,
        form: dict,
        registration: ClientRegistration,
        *,
        endpoint_name: str,
    ) -> TokenSet:
        if not endpoint:
            raise DiscoveryError(f"Los metadatos no incluyen {endpoint_name}.")
        data = dict(form)
        auth = None
        if registration.client_secret:
            if registration.token_endpoint_auth_method == "client_secret_basic":
                auth = (registration.client_id, registration.client_secret)
            else:
                data["client_secret"] = registration.client_secret

        response = self._client.post(endpoint, data=data, auth=auth)
        try:
            body = response.json()
        except ValueError:
            body = {}
        if response.status_code != 200:
            error = body.get("error") if isinstance(body, dict) else None
            detail = f" ({error})" if error else ""
            raise TokenExchangeError(
                f"COROS rechazó la operación de token (HTTP {response.status_code}){detail}."
            )
        if not isinstance(body, dict) or not body.get("access_token"):
            raise TokenExchangeError("La respuesta de token no incluyó access_token.")

        expires_in = body.get("expires_in")
        try:
            seconds = int(expires_in) if expires_in is not None else 3600
        except (TypeError, ValueError):
            seconds = 3600
        return TokenSet(
            access_token=str(body["access_token"]),
            refresh_token=body.get("refresh_token"),
            token_type=str(body.get("token_type") or "Bearer"),
            scope=body.get("scope"),
            expires_at=utcnow() + timedelta(seconds=max(seconds, 0)),
            raw=body,
        )

    def _first_json(self, urls: list[str]) -> dict | None:
        for url in urls:
            try:
                response = self._client.get(url)
            except httpx.HTTPError:
                continue
            if response.status_code != 200:
                continue
            try:
                payload = response.json()
            except ValueError:
                continue
            if isinstance(payload, dict):
                return payload
        return None
