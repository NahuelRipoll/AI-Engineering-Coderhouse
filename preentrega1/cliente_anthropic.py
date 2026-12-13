"""Adaptador asíncrono para la API Messages de Anthropic."""

from collections.abc import AsyncIterator

from anthropic import NOT_GIVEN, AsyncAnthropic
from pydantic import SecretStr

from base import BaseLLMClient
from errores import controlar_errores
from schemas import ChatMessage, ModelConfig, ModelResponse


class AnthropicClient(BaseLLMClient):
    def __init__(self, api_key: SecretStr, model: str) -> None:
        self.client = AsyncAnthropic(
            api_key=api_key.get_secret_value(), timeout=30.0, max_retries=2
        )
        self.model = model

    def _request(self, messages: list[ChatMessage], params: ModelConfig) -> dict:
        system = "\n".join(message.content for message in messages if message.role == "system")
        return {
            "model": self.model,
            "system": system or NOT_GIVEN,
            "messages": [message.model_dump() for message in messages if message.role != "system"],
            "max_tokens": params.max_tokens,
        }

    async def generate(self, messages: list[ChatMessage], params: ModelConfig) -> ModelResponse:
        with controlar_errores("Anthropic"):
            response = await self.client.messages.create(**self._request(messages, params))
            content = "".join(block.text for block in response.content if block.type == "text")
        return ModelResponse(provider="anthropic", content=content)

    async def stream(self, messages: list[ChatMessage], params: ModelConfig) -> AsyncIterator[str]:
        with controlar_errores("Anthropic"):
            async with self.client.messages.stream(**self._request(messages, params)) as response:
                async for fragment in response.text_stream:
                    yield fragment

    async def aclose(self) -> None:
        await self.client.close()
