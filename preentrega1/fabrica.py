"""Selecciona el cliente que corresponde a la configuración."""

from base import BaseLLMClient
from cliente_anthropic import AnthropicClient
from cliente_mock import MockClient
from cliente_openai import OpenAIClient
from config import Settings
from errores import LLMError


class AsyncLLMManager:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings if settings is not None else Settings.from_env()

    def create_client(self) -> BaseLLMClient:
        settings = self.settings

        if settings.llm_provider == "openai":
            if not settings.openai_api_key:
                raise LLMError("Falta OPENAI_API_KEY para usar OpenAI.")
            return OpenAIClient(settings.openai_api_key, settings.openai_model)

        if settings.llm_provider == "anthropic":
            if not settings.anthropic_api_key:
                raise LLMError("Falta ANTHROPIC_API_KEY para usar Anthropic.")
            return AnthropicClient(settings.anthropic_api_key, settings.anthropic_model)

        return MockClient()
