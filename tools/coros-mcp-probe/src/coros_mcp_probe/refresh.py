from __future__ import annotations

import json

import httpx

from .config import Settings
from .discovery import discover
from .storage import FileStorage


def load_authorization_server(settings: Settings) -> dict:
    path = settings.out_dir / "discovery.json"
    if path.exists():
        try:
            data = json.loads(path.read_text())
        except ValueError:
            data = {}
        metadata = data.get("authorization_server")
        if isinstance(metadata, dict) and metadata.get("token_endpoint"):
            return metadata
    return discover(settings, verbose=False).authorization_server


def build_refresh_form(
    tokens: dict,
    client_info: dict,
    mcp_url: str,
    *,
    include_resource: bool = True,
) -> dict[str, str]:
    form = {
        "grant_type": "refresh_token",
        "refresh_token": str(tokens["refresh_token"]),
        "client_id": str(client_info["client_id"]),
    }
    if include_resource:
        form["resource"] = mcp_url
    client_secret = client_info.get("client_secret")
    if client_secret and client_info.get("token_endpoint_auth_method") != "client_secret_basic":
        form["client_secret"] = str(client_secret)
    return form


def apply_refresh_response(tokens: dict, body: dict) -> tuple[dict, bool]:
    previous = tokens.get("refresh_token")
    merged = dict(tokens)
    merged.update(body)
    rotated = bool(body.get("refresh_token")) and body["refresh_token"] != previous
    return merged, rotated


def refresh(settings: Settings) -> int:
    storage = FileStorage(settings.state_file)
    state = storage.read_raw()
    tokens = state.get("tokens") or {}
    client_info = state.get("client_info") or {}

    if not tokens.get("refresh_token"):
        print(
            "La sesión no tiene refresh_token: se requiere reautenticación periódica "
            "(flujo 'Reconectar COROS')."
        )
        return 2
    if not client_info.get("client_id"):
        print("La sesión no tiene client_id; ejecutá el login de nuevo.")
        return 2

    metadata = load_authorization_server(settings)
    token_endpoint = metadata.get("token_endpoint")
    if not token_endpoint:
        print("Los metadatos no incluyen token_endpoint.")
        return 1

    form = build_refresh_form(tokens, client_info, settings.mcp_url)
    auth: tuple[str, str] | None = None
    if client_info.get("token_endpoint_auth_method") == "client_secret_basic":
        secret = client_info.get("client_secret")
        if secret:
            auth = (str(client_info["client_id"]), str(secret))

    with httpx.Client(follow_redirects=True, timeout=30) as http:
        response = http.post(str(token_endpoint), data=form, auth=auth)

        if response.status_code == 400 and "resource" in form:
            try:
                error = response.json().get("error")
            except ValueError:
                error = None
            if error == "invalid_target":
                print("El servidor rechazó el parámetro resource; reintentando sin él.")
                form.pop("resource")
                response = http.post(str(token_endpoint), data=form, auth=auth)

    print(f"HTTP {response.status_code}")
    try:
        body = response.json()
    except ValueError:
        body = {}
    if not isinstance(body, dict):
        body = {}

    if response.status_code != 200:
        print(
            "Error:",
            {key: body.get(key) for key in ("error", "error_description")},
        )
        return 1

    print("Campos recibidos:", sorted(body.keys()))
    print("expires_in:", body.get("expires_in"))
    merged, rotated = apply_refresh_response(tokens, body)
    print("Refresh token rotado:", "sí (nuevo token guardado)" if rotated else "no")

    from mcp.shared.auth import OAuthToken

    try:
        storage_tokens = OAuthToken.model_validate(merged)
    except Exception as exc:  # pragma: no cover - defensa ante respuestas inesperadas
        print(f"No se pudo guardar el token renovado: {exc}")
        return 1

    import asyncio

    asyncio.run(storage.set_tokens(storage_tokens))
    return 0
