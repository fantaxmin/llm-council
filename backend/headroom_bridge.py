"""Subprocess bridge to Headroom (runs under Headroom's own venv).

The backend runs on Python 3.10; Headroom is installed in a separate
venv (Python 3.13). Rather than installing Headroom into the backend
environment, we shell out to this script with the Headroom venv's
interpreter.

Protocol:
    stdin  : JSON {"text": "<raw document text>"}
    stdout : JSON {"text": "<compressed text>",
                   "tokens_before": int, "tokens_after": int}

On any failure it echoes the input text back with equal token counts,
so callers can always fall back to the raw text safely.
"""

import json
import sys


def main() -> None:
    raw = sys.stdin.read()
    try:
        text = json.loads(raw).get("text", "")
    except Exception:
        text = raw

    out = {"text": text, "tokens_before": 0, "tokens_after": 0}

    try:
        import headroom

        result = headroom.compress(
            [{"role": "user", "content": text}],
            model="claude-sonnet-4-5",
            optimize=True,
            compress_user_messages=True,
            min_tokens_to_compress=50,
        )
        compressed = result.messages[0].get("content", text)
        out = {
            "text": compressed,
            "tokens_before": result.tokens_before,
            "tokens_after": result.tokens_after,
        }
    except Exception as e:  # pragma: no cover - defensive
        print(f"headroom_bridge error: {e}", file=sys.stderr)

    sys.stdout.write(json.dumps(out))


if __name__ == "__main__":
    main()
