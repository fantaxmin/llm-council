"""Multi-provider LLM client (no OpenRouter).

Routes each "model" identifier to a local provider based on a prefix:

    claude:<alias>     -> Claude Code CLI in headless mode (uses your subscription)
    gemini:<model>     -> Google AI Studio REST API (free tier, GEMINI_API_KEY)
    ollama:<model>     -> local Ollama server (fully offline / private)

This keeps the same public surface as the old `openrouter.py`
(`query_model` / `query_models_parallel`) so `council.py` barely changes.
"""

import asyncio
import json
import tempfile
from typing import List, Dict, Any, Optional

import httpx

from .config import (
    GEMINI_API_KEY,
    GEMINI_API_URL,
    OLLAMA_API_URL,
    CLAUDE_CLI_BIN,
)

# A neutral working directory so the Claude CLI does NOT pick up this
# project's CLAUDE.md / settings when answering council questions.
_CLAUDE_CWD = tempfile.gettempdir()

# System prompt forcing a clean, single-shot text answer (no tool use).
_CLAUDE_SYSTEM = (
    "You are answering a single question as one of several independent models. "
    "Respond directly with text only. Do not use any tools, do not run commands, "
    "do not ask follow-up questions."
)


def _messages_to_prompt(messages: List[Dict[str, str]]) -> str:
    """Flatten a chat message list into a single prompt string.

    The council always sends a single user message, but we concatenate
    defensively in case that changes.
    """
    if len(messages) == 1 and messages[0].get("role") == "user":
        return messages[0].get("content", "")
    parts = []
    for m in messages:
        role = m.get("role", "user").upper()
        parts.append(f"{role}: {m.get('content', '')}")
    return "\n\n".join(parts)


async def _query_claude(
    model: str, messages: List[Dict[str, str]], timeout: float
) -> Optional[Dict[str, Any]]:
    """Query Claude via the local CLI in headless JSON mode."""
    prompt = _messages_to_prompt(messages)
    args = [
        CLAUDE_CLI_BIN,
        "-p",
        "--output-format", "json",
        "--model", model,
        "--append-system-prompt", _CLAUDE_SYSTEM,
    ]
    try:
        proc = await asyncio.create_subprocess_exec(
            *args,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=_CLAUDE_CWD,
        )
        stdout, stderr = await asyncio.wait_for(
            proc.communicate(input=prompt.encode()), timeout=timeout
        )
    except asyncio.TimeoutError:
        proc.kill()
        print(f"Error querying claude:{model}: timeout after {timeout}s")
        return None
    except Exception as e:
        print(f"Error querying claude:{model}: {e}")
        return None

    if proc.returncode != 0:
        print(f"Error querying claude:{model}: {stderr.decode()[:300]}")
        return None

    try:
        data = json.loads(stdout.decode())
    except json.JSONDecodeError:
        # Fallback: treat raw stdout as the answer
        text = stdout.decode().strip()
        return {"content": text, "reasoning_details": None} if text else None

    if data.get("is_error"):
        print(f"Error querying claude:{model}: {data.get('result')}")
        return None

    return {"content": data.get("result", ""), "reasoning_details": None}


async def _query_gemini(
    model: str, messages: List[Dict[str, str]], timeout: float
) -> Optional[Dict[str, Any]]:
    """Query Gemini via the Google AI Studio REST API (free tier)."""
    if not GEMINI_API_KEY:
        print("Error querying gemini: GEMINI_API_KEY not set in .env")
        return None

    contents = [
        {
            "role": "model" if m.get("role") == "assistant" else "user",
            "parts": [{"text": m.get("content", "")}],
        }
        for m in messages
    ]
    url = f"{GEMINI_API_URL}/{model}:generateContent"
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.post(
                url,
                headers={"x-goog-api-key": GEMINI_API_KEY},
                json={"contents": contents},
            )
            resp.raise_for_status()
            data = resp.json()
            parts = data["candidates"][0]["content"]["parts"]
            text = "".join(p.get("text", "") for p in parts)
            return {"content": text, "reasoning_details": None}
    except Exception as e:
        print(f"Error querying gemini:{model}: {e}")
        return None


async def _query_ollama(
    model: str, messages: List[Dict[str, str]], timeout: float
) -> Optional[Dict[str, Any]]:
    """Query a local Ollama model (fully offline / private)."""
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.post(
                OLLAMA_API_URL,
                json={"model": model, "messages": messages, "stream": False},
            )
            resp.raise_for_status()
            data = resp.json()
            return {
                "content": data["message"]["content"],
                "reasoning_details": None,
            }
    except Exception as e:
        print(f"Error querying ollama:{model}: {e}")
        return None


async def query_model(
    model: str,
    messages: List[Dict[str, str]],
    timeout: float = 180.0,
) -> Optional[Dict[str, Any]]:
    """Query a single model, dispatching by provider prefix.

    Args:
        model: "<provider>:<model>" e.g. "claude:sonnet", "gemini:gemini-2.5-flash",
               "ollama:llama3.2:latest"
        messages: List of {'role', 'content'} dicts
        timeout: Request timeout in seconds

    Returns:
        {'content': str, 'reasoning_details': None} or None on failure.
    """
    provider, _, sub_model = model.partition(":")
    if not sub_model:
        print(f"Error: model '{model}' missing provider prefix (e.g. 'claude:sonnet')")
        return None

    if provider == "claude":
        return await _query_claude(sub_model, messages, timeout)
    if provider == "gemini":
        return await _query_gemini(sub_model, messages, timeout)
    if provider == "ollama":
        return await _query_ollama(sub_model, messages, timeout)

    print(f"Error: unknown provider '{provider}' in model '{model}'")
    return None


async def query_models_parallel(
    models: List[str],
    messages: List[Dict[str, str]],
) -> Dict[str, Optional[Dict[str, Any]]]:
    """Query multiple models in parallel, returning {model: response_or_None}."""
    tasks = [query_model(model, messages) for model in models]
    responses = await asyncio.gather(*tasks)
    return {model: response for model, response in zip(models, responses)}
