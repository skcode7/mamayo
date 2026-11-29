from __future__ import annotations

import pytest

from coros_mcp_probe.redaction import assert_no_secrets, redact


def test_redact_nested_sensitive_keys() -> None:
    payload = {
        "access_token": "secret-access",
        "client": {"client_secret": "secret-client", "name": "probe"},
        "items": [{"refresh_token": "secret-refresh"}],
        "safe": "visible",
    }

    result = redact(payload)

    assert result["access_token"] == "***"
    assert result["client"]["client_secret"] == "***"
    assert result["client"]["name"] == "probe"
    assert result["items"][0]["refresh_token"] == "***"
    assert result["safe"] == "visible"


def test_assert_no_secrets_detects_leak() -> None:
    with pytest.raises(AssertionError):
        assert_no_secrets("token=abc", ["abc"])

    assert_no_secrets("sin secretos", ["abc"])
