"""Simula un proveedor para probar la aplicación sin credenciales."""

import asyncio
from collections.abc import AsyncIterator

from base import BaseLLMClient
from schemas import ChatMessage, ModelConfig, ModelResponse


RESPUESTA = "La entropía mide cuántas configuraciones microscópicas son compatibles con el estado de un sistema."


class MockClient(BaseLLMClient):
    async def generate(self, messages: list[ChatMessage], params: ModelConfig) -> ModelResponse:
        await asyncio.sleep(0.2)
        return ModelResponse(provider="mock", content=RESPUESTA)

    async def stream(self, messages: list[ChatMessage], params: ModelConfig) -> AsyncIterator[str]:
        for index, word in enumerate(RESPUESTA.split()):
            await asyncio.sleep(0.05)
            yield f" {word}" if index else word
