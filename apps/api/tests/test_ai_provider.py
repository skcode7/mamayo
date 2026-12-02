from __future__ import annotations

import httpx
import pytest

from app.ai.base import AIMessage, AIProviderError
from app.ai.openrouter import OpenRouterProvider


def provider(handler) -> OpenRouterProvider:
    client = httpx.Client(transport=httpx.MockTransport(handler))
    return OpenRouterProvider(
        client=client,
        api_key="secret",
        base_url="https://openrouter.ai/api/v1",
        app_name="Mamayo",
        site_url="http://localhost:5173",
    )


def test_openrouter_generates_text_and_usage() -> None:
    captured: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["headers"] = dict(request.headers)
        captured["body"] = request.read().decode()
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": "Buen entrenamiento."}}],
                "usage": {"prompt_tokens": 10, "completion_tokens": 5},
            },
        )

    result = provider(handler).generate_text(
        model="deepseek/deepseek-v4.1-flash",
        messages=[AIMessage(role="user", content="analiza")],
        settings={"temperature": 0.1, "max_tokens": 100, "reasoning": {"effort": "none"}},
    )

    assert result.text == "Buen entrenamiento."
    assert result.input_tokens == 10
    assert result.output_tokens == 5
    assert captured["url"] == "https://openrouter.ai/api/v1/chat/completions"
    assert captured["headers"]["authorization"] == "Bearer secret"
    assert captured["headers"]["x-title"] == "Mamayo"
    assert '"temperature":0.1' in captured["body"].replace(" ", "")
    assert '"max_tokens":100' in captured["body"].replace(" ", "")
    assert '"reasoning":{"effort":"none"}' in captured["body"].replace(" ", "")


def test_openrouter_http_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500, json={"error": "boom"})

    with pytest.raises(AIProviderError, match="500"):
        provider(handler).generate_text(
            model="model", messages=[AIMessage(role="user", content="x")]
        )


def test_openrouter_invalid_response() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"choices": []})

    with pytest.raises(AIProviderError, match="inválida"):
        provider(handler).generate_text(
            model="model", messages=[AIMessage(role="user", content="x")]
        )


def test_openrouter_timeout_and_network() -> None:
    def timeout(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timeout", request=request)

    with pytest.raises(AIProviderError, match="tiempo"):
        provider(timeout).generate_text(
            model="model", messages=[AIMessage(role="user", content="x")]
        )

    def network(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("sin red", request=request)

    with pytest.raises(AIProviderError, match="Error de red"):
        provider(network).generate_text(
            model="model", messages=[AIMessage(role="user", content="x")]
        )
