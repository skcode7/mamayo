from __future__ import annotations

import httpx

from .base import AIMessage, AIProviderError, AITextResult


class OpenRouterProvider:
    def __init__(
        self,
        *,
        client: httpx.Client | None = None,
        api_key: str,
        base_url: str,
        app_name: str,
        site_url: str | None = None,
        timeout: float = 60.0,
    ) -> None:
        self.client = client
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.app_name = app_name
        self.site_url = site_url
        self.timeout = timeout

    def generate_text(
        self,
        *,
        model: str,
        messages: list[AIMessage],
        settings: dict | None = None,
    ) -> AITextResult:
        options = settings or {}
        payload = {
            "model": model,
            "messages": [
                {"role": message.role, "content": message.content}
                for message in messages
            ],
            "temperature": options.get("temperature", 0.2),
            "max_tokens": options.get("max_tokens", 2500),
        }
        reasoning = options.get("reasoning")
        if reasoning is not None:
            payload["reasoning"] = reasoning
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "X-Title": self.app_name,
        }
        if self.site_url:
            headers["HTTP-Referer"] = self.site_url

        try:
            if self.client is None:
                with httpx.Client(timeout=self.timeout) as client:
                    response = client.post(
                        f"{self.base_url}/chat/completions",
                        json=payload,
                        headers=headers,
                        timeout=self.timeout,
                    )
            else:
                response = self.client.post(
                    f"{self.base_url}/chat/completions",
                    json=payload,
                    headers=headers,
                    timeout=self.timeout,
                )
        except httpx.TimeoutException as exc:
            raise AIProviderError("El proveedor de IA no respondió a tiempo.") from exc
        except httpx.HTTPError as exc:
            raise AIProviderError(
                f"Error de red con el proveedor de IA: {type(exc).__name__}."
            ) from exc

        if response.status_code >= 400:
            raise AIProviderError(
                f"El proveedor de IA respondió {response.status_code}."
            )

        try:
            body = response.json()
            content = body["choices"][0]["message"]["content"]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise AIProviderError(
                "El proveedor de IA devolvió una respuesta inválida."
            ) from exc
        if not isinstance(content, str) or not content.strip():
            if body.get("choices", [{}])[0].get("finish_reason") == "length":
                raise AIProviderError(
                    "El modelo agotó el límite de tokens antes de responder. "
                    "Aumenta max_tokens o cambia de modelo."
                )
            raise AIProviderError("El proveedor de IA devolvió un texto vacío.")

        usage = body.get("usage") or {}
        input_tokens = usage.get("prompt_tokens")
        output_tokens = usage.get("completion_tokens")
        return AITextResult(
            text=content.strip(),
            input_tokens=int(input_tokens) if input_tokens is not None else None,
            output_tokens=int(output_tokens) if output_tokens is not None else None,
        )
