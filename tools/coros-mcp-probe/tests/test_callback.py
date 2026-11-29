from __future__ import annotations

import pytest

from coros_mcp_probe.callback import StateTracker, parse_callback_query


def test_parse_success_callback() -> None:
    data = parse_callback_query("code=abc123&state=xyz")
    assert data.code == "abc123"
    assert data.state == "xyz"
    assert data.error is None


def test_parse_error_callback() -> None:
    data = parse_callback_query("error=access_denied&error_description=User+denied")
    assert data.error == "access_denied"
    assert data.error_description == "User denied"
    assert data.code is None


def test_state_tracker_accepts_matching_state() -> None:
    tracker = StateTracker()
    tracker.remember_from_url("https://auth/authorize?client_id=x&state=expected")
    tracker.validate("expected")


def test_state_tracker_rejects_mismatch() -> None:
    tracker = StateTracker()
    tracker.remember_from_url("https://auth/authorize?client_id=x&state=expected")
    with pytest.raises(RuntimeError, match="State inválido"):
        tracker.validate("otro")


def test_state_tracker_requires_expected_state() -> None:
    tracker = StateTracker()
    with pytest.raises(RuntimeError, match="No se registró"):
        tracker.validate("cualquiera")
