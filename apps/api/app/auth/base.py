from __future__ import annotations

from typing import Protocol


class OtpProviderError(RuntimeError):
    pass


class OtpProvider(Protocol):
    async def request_code(self, email: str) -> None: ...

    async def validate_code(self, email: str, code: int) -> bool: ...
