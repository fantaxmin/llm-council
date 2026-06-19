"""Configuration for the LLM Council."""

import os
import shutil
from dotenv import load_dotenv

load_dotenv()

# --- Providers (no OpenRouter) ---------------------------------------------
# Each council "model" is "<provider>:<model>":
#   claude:<alias>   -> Claude Code CLI (your subscription, no API tokens)
#   gemini:<model>   -> Google AI Studio REST API (free tier)
#   ollama:<model>   -> local Ollama server (offline / private)

# Google AI Studio key (https://aistudio.google.com/apikey) -> .env GEMINI_API_KEY
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models"

# Local Ollama chat endpoint
OLLAMA_API_URL = os.getenv("OLLAMA_API_URL", "http://localhost:11434/api/chat")

# Path to the Claude CLI binary (falls back to whatever is on PATH)
CLAUDE_CLI_BIN = os.getenv("CLAUDE_CLI_BIN") or shutil.which("claude") or "claude"

# Council members
COUNCIL_MODELS = [
    "claude:sonnet",
    "gemini:gemini-2.5-flash",
    "ollama:llama3.2:latest",
]

# Chairman model - synthesizes final response (Claude = strongest, still free)
CHAIRMAN_MODEL = "claude:sonnet"

# Model used for cheap auxiliary tasks (conversation titles). Local = free.
TITLE_MODEL = "ollama:llama3.2:latest"

# --- Multi-turn history (rolling summary) -----------------------------------
# To keep tokens bounded, only the last N exchanges are sent verbatim; older
# turns are condensed into a short summary by a local (free) model.
SUMMARY_MODEL = os.getenv("SUMMARY_MODEL", "ollama:llama3.2:latest")
HISTORY_RECENT_TURNS = int(os.getenv("HISTORY_RECENT_TURNS", "2"))

# --- PDF documents + Headroom compression ----------------------------------
# Headroom lives in its own venv (Python 3.13). We shell out to its
# interpreter via backend/headroom_bridge.py to compress document text.
HEADROOM_PYTHON = os.getenv(
    "HEADROOM_PYTHON",
    os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
        "headroom",
        "headroom-env",
        "bin",
        "python",
    ),
)
# Compress extracted PDF text with Headroom before sending to the council.
USE_HEADROOM = os.getenv("USE_HEADROOM", "1") not in ("0", "false", "False")
# Max number of PDFs accepted per message.
MAX_PDF_FILES = int(os.getenv("MAX_PDF_FILES", "2"))

# Data directory for conversation storage
DATA_DIR = "data/conversations"
