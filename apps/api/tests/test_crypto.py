from __future__ import annotations

import pytest
from cryptography.fernet import Fernet

from app.crypto import CryptoError, TokenCipher


def test_encrypt_decrypt_round_trip() -> None:
    cipher = TokenCipher(Fernet.generate_key().decode())
    payload = {"access_token": "secret", "refresh_token": "rotating"}

    encrypted = cipher.encrypt_json(payload)

    assert "secret" not in encrypted
    assert cipher.decrypt_json(encrypted) == payload


def test_invalid_ciphertext_fails() -> None:
    cipher = TokenCipher(Fernet.generate_key().decode())
    with pytest.raises(CryptoError):
        cipher.decrypt_json("no-es-un-token")
