"""Convierte los errores de los SDK en mensajes seguros para la aplicación."""

from collections.abc import Iterator
from contextlib import contextmanager

import anthropic
import httpx2
import openai


class LLMError(Exception):
    """Error controlado de configuración o comunicación con un proveedor."""


@contextmanager
def controlar_errores(proveedor: str) -> Iterator[None]:
    try:
        yield
    except (openai.AuthenticationError, anthropic.AuthenticationError):
        raise LLMError(f"{proveedor}: la API key es inválida o venció.") from None
    except (openai.RateLimitError, anthropic.RateLimitError):
        raise LLMError(f"{proveedor}: límite de solicitudes o cuota alcanzado.") from None
    except (openai.APITimeoutError, anthropic.APITimeoutError, httpx2.TimeoutException):
        raise LLMError(f"{proveedor}: se agotó el tiempo de espera.") from None
    except (openai.APIConnectionError, anthropic.APIConnectionError, httpx2.TransportError):
        raise LLMError(f"{proveedor}: no se pudo conectar al servicio.") from None
    except (openai.APIError, anthropic.APIError):
        raise LLMError(f"{proveedor}: el servicio no pudo completar la solicitud.") from None
