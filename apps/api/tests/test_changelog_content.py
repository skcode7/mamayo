from __future__ import annotations

from app.changelog.content import build_summary, hash_content, normalize_content


def test_line_endings_do_not_change_hash() -> None:
    assert normalize_content("uno\r\ndos\r\ntres") == "uno\ndos\ntres"
    assert normalize_content("uno\rdos") == "uno\ndos"
    assert hash_content("uno\r\ndos\r\n") == hash_content("uno\ndos\n")


def test_bom_is_ignored() -> None:
    assert hash_content("\ufeffcontenido") == hash_content("contenido")


def test_initial_summary_marks_first_capture() -> None:
    summary = build_summary(None, "linea uno\nlinea dos")
    assert summary.startswith("Primera captura")
    assert "linea uno" in summary


def test_summary_without_changes() -> None:
    assert build_summary("igual", "igual") == "Sin diferencias de contenido."


def test_summary_is_limited() -> None:
    previous = "\n".join(f"antes {index}" for index in range(200))
    current = "\n".join(f"despues {index}" for index in range(200))
    summary = build_summary(previous, current)
    assert "resumen truncado" in summary
    assert len(summary.splitlines()) <= 81
