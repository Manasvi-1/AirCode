"""Demo mock LLM — GPU-free funder/PoC path when Ollama is unavailable."""

from __future__ import annotations

import time
import uuid
from typing import Any


def mock_chat_completion(
    *,
    model: str,
    messages: list[dict[str, Any]],
    context_blocks: list[str] | None = None,
) -> dict[str, Any]:
    user = ""
    for m in reversed(messages):
        if m.get("role") == "user":
            user = str(m.get("content") or "")
            break
    cites = ""
    if context_blocks:
        cites = "\n\nSources:\n" + "\n".join(f"- {c[:120]}" for c in context_blocks[:5])
    answer = (
        "AirCode mock assistant (offline demo mode). "
        "Never phones home; inference stays on this appliance.\n\n"
        f"You asked: {user[:500] or '(empty)'}"
        f"{cites}\n\n"
        "For production PoCs, disable AIRCODE_DEMO_MOCK and serve a local code model via Ollama."
    )
    return {
        "id": f"chatcmpl-mock-{uuid.uuid4().hex[:12]}",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": model,
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": answer},
                "finish_reason": "stop",
            }
        ],
        "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
        "aircode_mock": True,
    }


def mock_models() -> dict[str, Any]:
    return {
        "object": "list",
        "data": [
            {"id": "qwen2.5-coder:14b", "object": "model", "owned_by": "aircode-mock"},
            {"id": "nomic-embed-text", "object": "model", "owned_by": "aircode-mock"},
        ],
        "aircode_mock": True,
    }


async def mock_stream_bytes(content: str):
    """Yield a minimal OpenAI-style SSE stream."""
    import json

    chunk = {
        "id": "chatcmpl-mock-stream",
        "object": "chat.completion.chunk",
        "choices": [{"index": 0, "delta": {"content": content}, "finish_reason": None}],
    }
    yield f"data: {json.dumps(chunk)}\n\n".encode()
    yield b"data: [DONE]\n\n"
