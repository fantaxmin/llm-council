"""PDF text extraction with optional Headroom compression.

Headroom is OPTIONAL. If it is not installed/available, documents are
still attached to the council query using the raw extracted text.
"""

import asyncio
import io
import json
import os
from typing import List, Dict, Any

from pypdf import PdfReader

from .config import HEADROOM_PYTHON, USE_HEADROOM

_BRIDGE = os.path.join(os.path.dirname(__file__), "headroom_bridge.py")


def headroom_available() -> bool:
    """True if Headroom compression can actually be used."""
    return USE_HEADROOM and os.path.exists(HEADROOM_PYTHON) and os.path.exists(_BRIDGE)


def extract_pdf_text(data: bytes) -> str:
    """Extract plain text from PDF bytes (best-effort, never raises)."""
    try:
        reader = PdfReader(io.BytesIO(data))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n\n".join(pages).strip()
    except Exception as e:
        print(f"PDF extraction error: {e}")
        return ""


async def _compress(text: str) -> Dict[str, Any]:
    """Compress text via the Headroom bridge subprocess.

    Returns {'text', 'tokens_before', 'tokens_after'}. Falls back to the
    raw text on any failure.
    """
    fallback = {"text": text, "tokens_before": 0, "tokens_after": 0}
    if not headroom_available() or not text:
        return fallback
    try:
        proc = await asyncio.create_subprocess_exec(
            HEADROOM_PYTHON, _BRIDGE,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL,
        )
        stdout, _ = await asyncio.wait_for(
            proc.communicate(input=json.dumps({"text": text}).encode()),
            timeout=120,
        )
        out = json.loads(stdout.decode())
        return out if out.get("text") else fallback
    except Exception as e:
        print(f"Headroom compression skipped: {e}")
        return fallback


async def process_pdfs(files: List[Dict[str, bytes]]) -> Dict[str, Any]:
    """Extract (and optionally compress) a list of PDF files.

    Args:
        files: list of {'filename': str, 'data': bytes}

    Returns:
        {
          'context': str,          # text block to append to the council query
          'documents': [ {filename, tokens_before, tokens_after, compressed} ]
        }
    """
    documents = []
    blocks = []
    for f in files:
        text = extract_pdf_text(f["data"])
        if not text:
            documents.append({
                "filename": f["filename"],
                "tokens_before": 0, "tokens_after": 0,
                "compressed": False, "error": "no extractable text",
            })
            continue
        result = await _compress(text)
        compressed = (
            result["tokens_after"] > 0
            and result["tokens_after"] < result["tokens_before"]
        )
        documents.append({
            "filename": f["filename"],
            "tokens_before": result["tokens_before"],
            "tokens_after": result["tokens_after"],
            "compressed": compressed,
        })
        blocks.append(
            f"--- Document: {f['filename']} ---\n{result['text']}"
        )

    context = ""
    if blocks:
        context = (
            "The user attached the following document(s). Use them as context "
            "when answering.\n\n" + "\n\n".join(blocks)
        )
    return {"context": context, "documents": documents}
