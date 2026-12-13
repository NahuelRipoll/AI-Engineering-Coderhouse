# Preentrega 1 · Cliente de LLM robusto y asíncrono

El programa pregunta «¿Qué es la entropía?» en dos modos. Primero espera la respuesta completa y después muestra una nueva respuesta por fragmentos. El mismo `main.py` funciona con OpenAI, Anthropic y un proveedor simulado.

## Ejecutar en PowerShell

Desde la carpeta de este proyecto, con Python 3.12 instalado:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe main.py
```

En macOS o Linux, usá `python3.12 -m venv .venv` y reemplazá `.\.venv\Scripts\python.exe` por `./.venv/bin/python`. Para crear el archivo de configuración, usá `cp -n .env.example .env`.

Con `LLM_PROVIDER=mock` podés probar sin claves ni solicitudes a los proveedores. La demo muestra una salida como esta, con la segunda respuesta apareciendo por fragmentos:

```text
--- Modo normal ---
[mock] La entropía mide cuántas configuraciones microscópicas son compatibles con el estado de un sistema.

--- Modo streaming ---
La entropía mide cuántas configuraciones microscópicas son compatibles con el estado de un sistema.
```

## Variables de entorno

Editá el `.env` que está junto a `main.py`. Las variables definidas en la terminal tienen prioridad.

| Variable | Uso |
| --- | --- |
| `LLM_PROVIDER` | `mock`, `openai` o `anthropic`. El valor por defecto es `mock`. |
| `OPENAI_API_KEY` | Obligatoria al elegir `openai`. |
| `OPENAI_MODEL` | Identificador de un modelo compatible con Chat Completions. Valor por defecto `gpt-6-luna`. |
| `ANTHROPIC_API_KEY` | Obligatoria al elegir `anthropic`. |
| `ANTHROPIC_MODEL` | Identificador de un modelo compatible con Messages. Valor por defecto `claude-haiku-5-5`. |

Para probar un proveedor real, seleccioná su nombre y completá su clave. Una ejecución hace dos solicitudes y puede consumir créditos. Subí `.env.example` a GitHub y conservá tu `.env` solo en tu equipo.

## Cómo funciona

- `schemas.py` valida los mensajes y la configuración de generación. `temperature` admite valores entre 0 y 2 y `max_tokens` debe ser positivo.
- `AsyncLLMManager` lee la configuración y elige una implementación de `BaseLLMClient`. `generate()` devuelve un `ModelResponse` y `stream()` entrega fragmentos de texto mediante `yield`.
- OpenAI recibe el mensaje de sistema dentro de la lista de mensajes. Anthropic lo recibe en el argumento `system`. La temperatura se envía a GPT-6 Luna junto con `reasoning_effort="none"`. Los demás modelos usan su comportamiento predeterminado. [OpenAI](https://developers.openai.com/api/docs/guides/deployment-checklist) · [Anthropic](https://platform.claude.com/docs/en/models/haiku-5-5/overview)
- Los SDK usan un timeout de conexión y lectura de 30 segundos y hasta dos reintentos para errores transitorios. Si el proveedor sigue fallando, la aplicación muestra un mensaje controlado. Si se corta un stream que ya entregó texto, se informa el error y se conserva lo que se mostró.
