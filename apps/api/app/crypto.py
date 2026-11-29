from __future__ import annotations

import json

from cryptography.fernet import Fernet, InvalidToken


class CryptoError(ValueError):
    """No se pudo cifrar o descifrar un valor."""


class TokenCipher:
    def __init__(self, key: str) -> None:
        self._fernet = Fernet(key.encode())

    def encrypt_json(self, value: dict) -> str:
        try:
            payload = json.dumps(value, ensure_ascii=False).encode()
            return self._fernet.encrypt(payload).decode()
        except (TypeError, ValueError) as exc:
            raise CryptoError("No se pudo cifrar el valor.") from exc

    def decrypt_json(self, value: str) -> dict:
        try:
            payload = self._fernet.decrypt(value.encode())
            data = json.loads(payload)
        except (InvalidToken, ValueError, TypeError) as exc:
            raise CryptoError("No se pudo descifrar el valor.") from exc
        if not isinstance(data, dict):
            raise CryptoError("El valor descifrado no es un objeto.")
        return data
