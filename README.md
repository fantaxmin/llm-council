# LLM Council

![llmcouncil](header.jpg)

> 🌎 ¿Hablas español? Lee el [README en español](README.es.md).

The idea of this repo is that instead of asking a question to your favorite LLM provider (e.g. OpenAI GPT 5.1, Google Gemini 3.0 Pro, Anthropic Claude Sonnet 4.5, xAI Grok 4, eg.c), you can group them into your "LLM Council". This repo is a simple, local web app that essentially looks like ChatGPT except it uses OpenRouter to send your query to multiple LLMs, it then asks them to review and rank each other's work, and finally a Chairman LLM produces the final response.

In a bit more detail, here is what happens when you submit a query:

1. **Stage 1: First opinions**. The user query is given to all LLMs individually, and the responses are collected. The individual responses are shown in a "tab view", so that the user can inspect them all one by one.
2. **Stage 2: Review**. Each individual LLM is given the responses of the other LLMs. Under the hood, the LLM identities are anonymized so that the LLM can't play favorites when judging their outputs. The LLM is asked to rank them in accuracy and insight.
3. **Stage 3: Final response**. The designated Chairman of the LLM Council takes all of the model's responses and compiles them into a single final answer that is presented to the user.

## Vibe Code Alert

This project was 99% vibe coded as a fun Saturday hack because I wanted to explore and evaluate a number of LLMs side by side in the process of [reading books together with LLMs](https://x.com/karpathy/status/1990577951671509438). It's nice and useful to see multiple responses side by side, and also the cross-opinions of all LLMs on each other's outputs. I'm not going to support it in any way, it's provided here as is for other people's inspiration and I don't intend to improve it. Code is ephemeral now and libraries are over, ask your LLM to change it in whatever way you like.

## Setup

### 1. Install Dependencies

The project uses [uv](https://docs.astral.sh/uv/) for project management.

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

### 2. Configure API Key

Create a `.env` file in the project root:

```bash
OPENROUTER_API_KEY=sk-or-v1-...
```

Get your API key at [openrouter.ai](https://openrouter.ai/). Make sure to purchase the credits you need, or sign up for automatic top up.

### 3. Configure Models (Optional)

Edit `backend/config.py` to customize the council:

```python
COUNCIL_MODELS = [
    "openai/gpt-5.1",
    "google/gemini-3-pro-preview",
    "anthropic/claude-sonnet-4.5",
    "x-ai/grok-4",
]

CHAIRMAN_MODEL = "google/gemini-3-pro-preview"
```

## Running the Application

**Option 1: Use the start script**
```bash
./start.sh
```

**Option 2: Run manually**

Terminal 1 (Backend):
```bash
uv run python -m backend.main
```

Terminal 2 (Frontend):
```bash
cd frontend
npm run dev
```

Then open http://localhost:5173 in your browser.

## Optional Feature: Local & Subscription Providers (no OpenRouter)

If you don't want to spend OpenRouter credits, the council can also run on
providers you already pay a flat subscription for (or that are free), with no
per-token API billing. This is **additive** — OpenRouter still works exactly as
described above; this just adds new model backends.

`backend/providers.py` routes each council "model" by a `provider:` prefix:

| Identifier | Backend | Notes |
|---|---|---|
| `claude:sonnet` | Claude Code CLI in headless mode (`claude -p`) | Uses your Claude subscription, no API tokens |
| `gemini:gemini-2.5-flash` | Google AI Studio REST API | Free tier — get a key at [aistudio.google.com](https://aistudio.google.com/apikey) |
| `ollama:llama3.2:latest` | Local [Ollama](https://ollama.com) server | Fully offline / private |

To use them, set the council in `backend/config.py`:

```python
COUNCIL_MODELS = [
    "claude:sonnet",
    "gemini:gemini-2.5-flash",
    "ollama:llama3.2:latest",
]
CHAIRMAN_MODEL = "claude:sonnet"
```

and put your Gemini key in `.env` (see `.env.example`):

```bash
GEMINI_API_KEY=...
```

Requirements per provider: the `claude` CLI installed and logged in for `claude:`;
a running Ollama with the model pulled (`ollama pull llama3.2`) for `ollama:`.

## Optional Feature: PDF Attachments (with Headroom compression)

You can attach up to **2 PDF files** to your question. The backend extracts the
text (`pypdf`) and injects it as context for the whole council.

If [Headroom](https://github.com/chopratejas/headroom) is installed, the extracted
text is compressed first to save tokens — useful for document-heavy content
(Headroom compresses structured/document text, not conversational prose). Headroom
is **optional**: if it isn't available, the raw extracted text is used and the
backend logs which mode is active on startup. Configure via `.env`:

```bash
USE_HEADROOM=1                 # set 0 to disable
HEADROOM_PYTHON=/path/to/headroom-venv/bin/python
MAX_PDF_FILES=2
```

## Optional Feature: Multi-turn Conversations & Management

- **Delete conversations** from the sidebar (hover a conversation to reveal the 🗑 button).
- **Continue a thread**: the input box stays available so you can ask follow-ups.
  To keep token usage bounded, only the last `HISTORY_RECENT_TURNS` exchanges are
  sent verbatim; older turns are condensed into a short summary by a local model
  (`SUMMARY_MODEL`, e.g. Ollama — free, no Claude/Gemini tokens). Configure via `.env`:

```bash
HISTORY_RECENT_TURNS=2
SUMMARY_MODEL=ollama:llama3.2:latest
```

## Tech Stack

- **Backend:** FastAPI (Python 3.10+), async httpx, OpenRouter API
- **Optional providers:** Claude Code CLI, Google AI Studio, Ollama
- **PDF:** pypdf + optional Headroom compression (subprocess bridge)
- **Frontend:** React + Vite, react-markdown for rendering
- **Storage:** JSON files in `data/conversations/`
- **Package Management:** uv for Python, npm for JavaScript
