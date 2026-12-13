"""Demuestra generación y streaming a través del mismo cliente."""

import asyncio
from contextlib import aclosing

from pydantic import ValidationError

from errores import LLMError
from fabrica import AsyncLLMManager
from schemas import ChatMessage, ModelConfig


async def main() -> None:
    try:
        client = AsyncLLMManager().create_client()
    except ValidationError as error:
        fields = ", ".join(
            str(item["loc"][0]).upper() for item in error.errors(include_input=False)
        )
        print(f"Configuración inválida. Revisá estas variables: {fields}.")
        return
    except LLMError as error:
        print(f"Error: {error}")
        return

    messages = [
        ChatMessage(role="system", content="Respondé en español en una o dos oraciones."),
        ChatMessage(role="user", content="¿Qué es la entropía?"),
    ]
    params = ModelConfig(temperature=0.5, max_tokens=512)

    async with aclosing(client):
        print("--- Modo normal ---")
        try:
            response = await client.generate(messages, params)
            print(f"[{response.provider}] {response.content}")
        except LLMError as error:
            print(f"Error: {error}")

        print("\n--- Modo streaming ---")
        try:
            async for fragment in client.stream(messages, params):
                print(fragment, end="", flush=True)
            print()
        except LLMError as error:
            print(f"\nError de streaming: {error}")


if __name__ == "__main__":
    asyncio.run(main())
