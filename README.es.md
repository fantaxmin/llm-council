# LLM Council (Consejo de LLMs)

![llmcouncil](header.jpg)

> 🌎 README en español para la comunidad hispana. La versión original en inglés está en [`README.md`](README.md).

La idea de este repo es que, en lugar de hacerle una pregunta a tu LLM favorito (por ejemplo OpenAI GPT 5.1, Google Gemini 3.0 Pro, Anthropic Claude Sonnet 4.5, xAI Grok 4, etc.), los agrupes en tu **"Consejo de LLMs"**. Es una pequeña app web local que se ve como ChatGPT, pero envía tu consulta a varios LLMs, les pide que revisen y rankeen el trabajo de los demás, y finalmente un LLM **Presidente (Chairman)** produce la respuesta final.

Cuando envías una consulta ocurre lo siguiente:

1. **Etapa 1: Primeras opiniones.** La consulta se le da a todos los LLMs por separado y se recogen sus respuestas. Se muestran en pestañas para que las puedas inspeccionar una por una.
2. **Etapa 2: Revisión.** Cada LLM recibe las respuestas de los demás. Por debajo, las identidades se **anonimizan** (Respuesta A, B, C…) para que ningún modelo "juegue a favoritos" al evaluar. Se les pide rankear por precisión y profundidad.
3. **Etapa 3: Respuesta final.** El Presidente del consejo toma todas las respuestas y las sintetiza en una sola respuesta final para el usuario.

## ⚠️ Aviso "Vibe Code"

Este proyecto fue 99% "vibe codeado" como un hack divertido de sábado. Se comparte tal cual, como inspiración. El autor original no le da soporte. Siéntete libre de pedirle a tu LLM que lo modifique como quieras.

## Requisitos

- [uv](https://docs.astral.sh/uv/) para el backend (Python 3.10+)
- Node.js + npm (o pnpm) para el frontend
- Una de estas opciones para los modelos:
  - **OpenRouter** (forma original), o
  - **Proveedores locales/por suscripción** (ver más abajo): Claude CLI, Gemini (AI Studio) y/o Ollama

## Instalación

### 1. Dependencias

**Backend:**
```bash
uv sync
```

**Frontend:**
```bash
cd frontend
npm install
cd ..
```

### 2. Configurar las claves

Copia el archivo de ejemplo y complétalo:

```bash
cp .env.example .env
```

- Para **OpenRouter** (opción original): agrega `OPENROUTER_API_KEY=sk-or-v1-...` (consíguela en [openrouter.ai](https://openrouter.ai/) y compra créditos).
- Para **Gemini gratis**: agrega `GEMINI_API_KEY=...` (consíguela gratis en [aistudio.google.com](https://aistudio.google.com/apikey)).

> 🔒 El `.env` está en `.gitignore`, así que tus claves **nunca** se suben al repo.

### 3. Configurar los modelos (opcional)

Edita `backend/config.py` para personalizar el consejo. Ver la sección de proveedores abajo.

## Cómo ejecutar

**Opción 1: script de inicio**
```bash
./start.sh
```

**Opción 2: manual**

Terminal 1 (Backend):
```bash
uv run python -m backend.main
```

Terminal 2 (Frontend):
```bash
cd frontend
npm run dev
```

Luego abre http://localhost:5173 en tu navegador.

---

## ✨ Feature: Proveedores locales y por suscripción (sin OpenRouter)

Si no quieres gastar créditos de OpenRouter, el consejo también puede correr con
proveedores que ya pagas con una **suscripción plana** (o que son gratis), **sin
cobro por token**. Esto es **aditivo**: OpenRouter sigue funcionando igual; esto
solo agrega nuevos backends de modelos.

`backend/providers.py` enruta cada "modelo" del consejo según un prefijo `proveedor:`:

| Identificador | Backend | Notas |
|---|---|---|
| `claude:sonnet` | CLI de Claude Code en modo headless (`claude -p`) | Usa tu suscripción de Claude, sin tokens de API |
| `gemini:gemini-2.5-flash` | API REST de Google AI Studio | Tier gratis — clave en [aistudio.google.com](https://aistudio.google.com/apikey) |
| `ollama:llama3.2:latest` | Servidor local de [Ollama](https://ollama.com) | 100% offline / privado |

Para usarlos, define el consejo en `backend/config.py`:

```python
COUNCIL_MODELS = [
    "claude:sonnet",
    "gemini:gemini-2.5-flash",
    "ollama:llama3.2:latest",
]
CHAIRMAN_MODEL = "claude:sonnet"
```

y pon tu clave de Gemini en `.env`:

```bash
GEMINI_API_KEY=...
```

**Requisitos por proveedor:**
- `claude:` → tener el CLI `claude` instalado y con sesión iniciada (tu suscripción).
- `gemini:` → una clave de Google AI Studio en `.env`.
- `ollama:` → Ollama corriendo y el modelo descargado (`ollama pull llama3.2`).

> ℹ️ Nota: el inicio de sesión del **Gemini CLI ya no funciona** para cuentas
> individuales (pide migrar a "Antigravity"). Por eso usamos la **clave REST de
> AI Studio**, que sí es gratis.

---

## 📎 Feature: Adjuntar PDFs (con compresión Headroom)

Puedes adjuntar hasta **2 archivos PDF** a tu pregunta. El backend extrae el texto
(`pypdf`) y lo inyecta como contexto para todo el consejo.

Si tienes [Headroom](https://github.com/chopratejas/headroom) instalado, el texto
extraído se **comprime** primero para ahorrar tokens — útil para documentos
extensos. (Headroom comprime texto estructurado/documentos, **no** prosa
conversacional.) Headroom es **opcional**: si no está disponible, se usa el texto
crudo, y el backend indica en el arranque qué modo está activo.

Configuración en `.env`:

```bash
USE_HEADROOM=1                 # pon 0 para desactivar
HEADROOM_PYTHON=/ruta/al/venv-headroom/bin/python
MAX_PDF_FILES=2
```

En la interfaz verás un botón **📎 PDF** (en la primera pregunta), los archivos
adjuntos como chips, y el ahorro de tokens por documento cuando Headroom está activo.

---

## ✨ Feature: Conversaciones multi-turno y gestión

- **Eliminar conversaciones** desde la barra lateral (pasa el cursor sobre una
  conversación para ver el botón 🗑).
- **Continuar un hilo**: el cuadro de entrada queda siempre disponible para hacer
  preguntas de seguimiento. Para no gastar tokens de más, solo se envían verbatim
  los últimos `HISTORY_RECENT_TURNS` intercambios; los turnos más viejos se
  condensan en un **resumen** generado por un modelo local (`SUMMARY_MODEL`, ej.
  Ollama — gratis, sin tokens de Claude/Gemini). Configurable en `.env`:

```bash
HISTORY_RECENT_TURNS=2
SUMMARY_MODEL=ollama:llama3.2:latest
```

## Stack Técnico

- **Backend:** FastAPI (Python 3.10+), httpx async, OpenRouter API
- **Proveedores opcionales:** CLI de Claude Code, Google AI Studio, Ollama
- **PDF:** pypdf + compresión opcional con Headroom (puente por subproceso)
- **Frontend:** React + Vite, react-markdown para el renderizado
- **Almacenamiento:** archivos JSON en `data/conversations/`
- **Gestión de paquetes:** uv para Python, npm para JavaScript

## Estructura del proyecto

```
backend/
  config.py         # modelos del consejo, claves, endpoints
  providers.py      # enrutamiento claude:/gemini:/ollama:
  openrouter.py     # cliente OpenRouter original (se conserva)
  council.py        # lógica de las 3 etapas
  documents.py      # extracción de PDF + compresión opcional
  headroom_bridge.py# puente al venv de Headroom
  main.py           # API FastAPI (incluye endpoint de streaming con PDFs)
  storage.py        # persistencia en JSON
frontend/
  src/              # app React (Vite)
```

## Licencia

Mismo espíritu que el proyecto original: se provee "tal cual" para inspiración.
