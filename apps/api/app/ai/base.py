from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class AIMessage:
    role: str
    content: str


@dataclass(frozen=True)
class AITextResult:
    text: str
    input_tokens: int | None = None
    output_tokens: int | None = None


class AIProviderError(RuntimeError):
    pass


class AIProvider(Protocol):
    def generate_text(
        self,
        *,
        model: str,
        messages: list[AIMessage],
        settings: dict | None = None,
    ) -> AITextResult: ...
