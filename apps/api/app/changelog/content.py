from __future__ import annotations

import difflib
import hashlib

MAX_SUMMARY_LINES = 80


def normalize_content(text: str) -> str:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    if normalized.startswith("\ufeff"):
        normalized = normalized[1:]
    return normalized


def hash_content(text: str) -> str:
    return hashlib.sha256(normalize_content(text).encode("utf-8")).hexdigest()


def build_summary(
    previous: str | None,
    current: str,
    *,
    max_lines: int = MAX_SUMMARY_LINES,
) -> str:
    if previous is None:
        lines = current.splitlines()
        body = "\n".join(lines[:max_lines])
        if len(lines) > max_lines:
            body += "\n... (resumen truncado)"
        return f"Primera captura del changelog.\n{body}" if body else "Primera captura del changelog."

    diff = list(
        difflib.unified_diff(
            previous.splitlines(),
            current.splitlines(),
            fromfile="anterior",
            tofile="actual",
            lineterm="",
        )
    )
    if not diff:
        return "Sin diferencias de contenido."
    body = "\n".join(diff[:max_lines])
    if len(diff) > max_lines:
        body += "\n... (resumen truncado)"
    return body
