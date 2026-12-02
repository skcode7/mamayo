from __future__ import annotations

import httpx

from ..config import Settings
from .base import OtpProviderError

SUBJECT = "Código de acceso a Mamayo"
CONTENT = (
    "<p>Tu código de acceso a Mamayo es <b>%code%</b>.</p>"
    "<p>Vence en 10 minutos. Si no lo pediste, ignora este mensaje.</p>"
)


class NopassOtpProvider:
    def __init__(self, settings: Settings, *, client: httpx.AsyncClient | None = None) -> None:
        self.base_url = settings.nopassme_api_url.rstrip("/")
        self.api_key = settings.nopassme_api_key
        self._client = client

    async def request_code(self, email: str) -> None:
        status, data = await self._post(
            "/verify/init",
            {
                "target": email,
                "target_type": "email",
                "subject": SUBJECT,
                "content": CONTENT,
                "expires_in": 600,
            },
        )
        if status >= 400 or not data.get("success"):
            raise OtpProviderError("NoPass rechazó la solicitud del código.")

    async def validate_code(self, email: str, code: int) -> bool:
        status, data = await self._post(
            "/verify/validate",
            {"target": email, "target_type": "email", "code": int(code)},
        )
        if status >= 500:
            raise OtpProviderError("NoPass no está disponible.")
        return status < 400 and bool(data.get("success"))

    async def _post(self, path: str, payload: dict) -> tuple[int, dict]:
        if not self.api_key:
            raise OtpProviderError("NoPass no está configurado.")
        client = self._client or httpx.AsyncClient(timeout=15)
        close = self._client is None
        try:
            response = await client.post(
                f"{self.base_url}{path}",
                headers={"X-Api-Key": self.api_key},
                json=payload,
            )
            if response.status_code >= 500:
                raise OtpProviderError("NoPass no está disponible.")
            try:
                data = response.json()
            except ValueError:
                data = {}
            return response.status_code, data
        except OtpProviderError:
            raise
        except httpx.HTTPError as exc:
            raise OtpProviderError("No se pudo conectar con NoPass.") from exc
        finally:
            if close:
                await client.aclose()
