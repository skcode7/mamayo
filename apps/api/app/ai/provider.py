from __future__ import annotations

from ..config import Settings
from ..models import AIModelConfig
from .base import AIProvider, AIProviderError
from .openrouter import OpenRouterProvider


def build_provider(config: AIModelConfig, settings: Settings) -> AIProvider:
    if config.provider != "openrouter":
        raise AIProviderError(
            f"Proveedor de IA no soportado: {config.provider}."
        )
    if not settings.openrouter_api_key:
        raise AIProviderError(
            "OPENROUTER_API_KEY no está configurada."
        )
    return OpenRouterProvider(
        api_key=settings.openrouter_api_key,
        base_url=config.base_url or settings.openrouter_base_url,
        app_name=settings.openrouter_app_name,
        site_url=settings.openrouter_site_url,
    )
