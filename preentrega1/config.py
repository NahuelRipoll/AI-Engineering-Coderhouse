"""Configuración local y variables de entorno."""

import os
from pathlib import Path
from typing import Literal

from dotenv import dotenv_values
from pydantic import BaseModel, Field, SecretStr


class Settings(BaseModel):
    llm_provider: Literal["mock", "openai", "anthropic"] = "mock"
    openai_api_key: SecretStr | None = None
    openai_model: str = Field(default="gpt-6-luna", min_length=1)
    anthropic_api_key: SecretStr | None = None
    anthropic_model: str = Field(default="claude-haiku-5-5", min_length=1)

    @classmethod
    def from_env(cls) -> "Settings":
        env_file = Path(__file__).with_name(".env")
        file_values = dotenv_values(env_file, interpolate=False)
        values = {}

        for field in cls.model_fields:
            name = field.upper()
            value = os.environ.get(name, file_values.get(name))
            if value is not None:
                values[field] = value.strip()

        return cls.model_validate(values)
