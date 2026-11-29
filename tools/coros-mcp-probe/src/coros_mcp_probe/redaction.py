from __future__ import annotations

from collections.abc import Iterable

SENSITIVE_MARKERS = ("token", "secret", "password", "authorization", "api_key", "apikey")


def redact(value):
    """Reemplaza valores sensibles en estructuras anidadas para poder imprimirlas."""
    if isinstance(value, dict):
        return {
            key: "***" if _is_sensitive(str(key)) else redact(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


def _is_sensitive(key: str) -> bool:
    lowered = key.lower()
    return any(marker in lowered for marker in SENSITIVE_MARKERS)


def assert_no_secrets(text: str, secrets: Iterable[str]) -> None:
    for secret in secrets:
        if secret and secret in text:
            raise AssertionError("La salida contiene un valor secreto.")
