"""Adaptador asíncrono para OpenAI Chat Completions."""

from collections.abc import AsyncIterator

from openai import AsyncOpenAI
from pydantic import SecretStr

from base import BaseLLMClient
from errores import controlar_errores
from schemas import ChatMessage, ModelConfig, ModelResponse


class OpenAIClient(BaseLLMClient):
    def __init__(self, api_key: SecretStr, model: str) -> None:
        self.client = AsyncOpenAI(
            api_key=api_key.get_secret_value(), timeout=30.0, max_retries=2
        )
        self.model = model

    def _request(self, messages: list[ChatMessage], params: ModelConfig) -> dict:
        request = {
            "model": self.model,
            "messages": [message.model_dump() for message in messages],
            "max_completion_tokens": params.max_tokens,
        }
        if self.model == "gpt-6-luna":
            request.update(reasoning_effort="none", temperature=params.temperature)
        return request

    async def generate(self, messages: list[ChatMessage], params: ModelConfig) -> ModelResponse:
        with controlar_errores("OpenAI"):
            response = await self.client.chat.completions.create(**self._request(messages, params))
            content = response.choices[0].message.content if response.choices else None
        return ModelResponse(provider="openai", content=content or "")

    async def stream(self, messages: list[ChatMessage], params: ModelConfig) -> AsyncIterator[str]:
        with controlar_errores("OpenAI"):
            response = await self.client.chat.completions.create(
                **self._request(messages, params), stream=True
            )
            async with response:
                async for chunk in response:
                    if chunk.choices and chunk.choices[0].delta.content:
                        yield chunk.choices[0].delta.content

    async def aclose(self) -> None:
        await self.client.close()
