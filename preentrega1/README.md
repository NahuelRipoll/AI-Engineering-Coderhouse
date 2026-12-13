# Preentrega 1 · Cliente de LLM robusto y asíncrono

El programa pregunta «¿Qué es la entropía?» en dos modos. Primero espera la respuesta completa y después muestra una nueva respuesta por fragmentos. El mismo `main.py` funciona con OpenAI, Anthropic y un proveedor simulado.

## 1. Preparar el entorno

Abrí una terminal en la carpeta `preentrega1`, donde están `main.py` y `requirements.txt`. Usá Python 3.12.

**Windows · PowerShell**

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

El primer comando debería mostrar `Python 3.12.x`. Si `python` apunta a otra versión, podés usar `py -3.12 -m venv .venv` cuando esa versión esté instalada en el launcher de Windows.

**macOS y Linux**

```bash
python3.12 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
if [ ! -f .env ]; then cp .env.example .env; fi
```

## 2. Probar con el proveedor simulado

La primera prueba funciona sin API keys y sin enviar solicitudes a OpenAI ni Anthropic. El comando fija el proveedor en `mock` incluso si ya tenés otro configurado en tu `.env`.

**Windows · PowerShell**

```powershell
$env:LLM_PROVIDER = 'mock'
.\.venv\Scripts\python.exe main.py
```

**macOS y Linux**

```bash
LLM_PROVIDER=mock ./.venv/bin/python main.py
```

En **Modo normal** vas a ver la respuesta completa en una línea. En **Modo streaming** el texto aparece por fragmentos. Al terminar, la consola debería verse así:

```text
--- Modo normal ---
[mock] La entropía mide cuántas configuraciones microscópicas son compatibles con el estado de un sistema.

--- Modo streaming ---
La entropía mide cuántas configuraciones microscópicas son compatibles con el estado de un sistema.
```

## 3. Probar con OpenAI o Anthropic

Completá en tu `.env` la clave del proveedor que quieras probar. Para probar los dos, completá las dos claves y ejecutá un bloque por proveedor. Cada ejecución hace **dos solicitudes de API**, una por modo, y puede consumir créditos.

| Proveedor | Clave que va en `.env` | Etiqueta esperada en modo normal |
| --- | --- | --- |
| OpenAI | `OPENAI_API_KEY` | `[openai]` |
| Anthropic | `ANTHROPIC_API_KEY` | `[anthropic]` |

**Windows · PowerShell**

```powershell
# OpenAI
$env:LLM_PROVIDER = 'openai'
.\.venv\Scripts\python.exe main.py

# Anthropic
$env:LLM_PROVIDER = 'anthropic'
.\.venv\Scripts\python.exe main.py
```

**macOS y Linux**

```bash
LLM_PROVIDER=openai ./.venv/bin/python main.py
LLM_PROVIDER=anthropic ./.venv/bin/python main.py
```

La prueba sale bien si aparece la etiqueta del proveedor bajo **Modo normal** y también ves texto bajo **Modo streaming**. Las dos respuestas pueden tener distinta redacción porque son solicitudes independientes.

## Configuración

El archivo `.env` va junto a `main.py`. Usá `.env.example` como plantilla y guardá las claves reales solo en tu equipo.

Las variables de la terminal tienen prioridad sobre el archivo. En PowerShell, `$env:LLM_PROVIDER` queda activo en esa sesión. Si querés volver a elegir el proveedor desde `.env`, abrí una terminal nueva o ejecutá `Remove-Item Env:LLM_PROVIDER`.

| Variable | Uso |
| --- | --- |
| `LLM_PROVIDER` | `mock`, `openai` o `anthropic`. El valor por defecto es `mock`. |
| `OPENAI_API_KEY` | Obligatoria al elegir `openai`. |
| `OPENAI_MODEL` | Identificador de un modelo compatible con Chat Completions. Valor por defecto `gpt-6-luna`. |
| `ANTHROPIC_API_KEY` | Obligatoria al elegir `anthropic`. |
| `ANTHROPIC_MODEL` | Identificador de un modelo compatible con Messages. Valor por defecto `claude-haiku-5-5`. |

## Si la prueba falla

| Qué ves | Qué revisar |
| --- | --- |
| `No module named ...` | Instalá `requirements.txt` con el Python de `.venv` y usá ese mismo ejecutable para iniciar `main.py`. |
| `Falta OPENAI_API_KEY` o `Falta ANTHROPIC_API_KEY` | Completá la variable correspondiente en `.env`. |
| La clave es inválida o venció | Revisá la clave del proveedor elegido. |
| Límite de solicitudes o cuota alcanzado | Revisá la cuota y el saldo del proyecto asociado a tu clave. |
| Error de conexión o tiempo de espera | Revisá tu conexión y volvé a intentar. |

## Cómo funciona

- `schemas.py` valida los mensajes y la configuración de generación. `temperature` admite valores entre 0 y 2 y `max_tokens` debe ser positivo.
- `AsyncLLMManager` lee la configuración y elige una implementación de `BaseLLMClient`. `generate()` devuelve un `ModelResponse` y `stream()` entrega fragmentos de texto mediante `yield`.
- OpenAI recibe el mensaje de sistema dentro de la lista de mensajes. Anthropic lo recibe en el argumento `system`. La temperatura se envía a GPT-6 Luna junto con `reasoning_effort="none"`. Los demás modelos usan su comportamiento predeterminado. [OpenAI](https://developers.openai.com/api/docs/guides/deployment-checklist) · [Anthropic](https://platform.claude.com/docs/en/models/haiku-5-5/overview)
- Los SDK usan un timeout de conexión y lectura de 30 segundos y hasta dos reintentos para errores transitorios. Si el proveedor sigue fallando, la aplicación muestra un mensaje controlado. Si se corta un stream que ya entregó texto, se informa el error y se conserva lo que se mostró.
