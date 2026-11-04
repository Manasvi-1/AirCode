"""AirCode Gateway — FastAPI entrypoint."""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import httpx
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, PlainTextResponse
from pydantic import BaseModel, Field

from aircode_gateway import __version__
from aircode_gateway.audit import AuditLogger
from aircode_gateway.auth import require_token
from aircode_gateway.config import Settings, get_settings
from aircode_gateway.ollama_proxy import OllamaProxy
from aircode_gateway.phonehome import PhoneHomeBlocked
from aircode_gateway.rag import RagStore


class ChatCompletionRequest(BaseModel):
    model: str = "qwen2.5-coder:14b"
    messages: list[dict[str, Any]]
    temperature: float | None = 0.2
    stream: bool | None = False
    max_tokens: int | None = None


class EmbeddingRequest(BaseModel):
    model: str = "nomic-embed-text"
    input: str | list[str]


class IndexRequest(BaseModel):
    documents: list[dict[str, str]] = Field(
        ..., description="List of {path, text} documents to index"
    )


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


def _prompt_preview(messages: list[dict[str, Any]]) -> str:
    parts = []
    for m in messages:
        parts.append(f"{m.get('role', '?')}:{m.get('content', '')}")
    return "\n".join(parts)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    app.state.settings = settings
    app.state.audit = AuditLogger(settings.audit_path, full_prompts=settings.audit_full_prompts)
    app.state.ollama = OllamaProxy(
        settings.ollama_base,
        phone_home=settings.phone_home,
        network_mode=settings.network_mode,
        timeout_s=settings.request_timeout_s,
    )
    app.state.rag = RagStore(settings.rag_path)
    app.state.audit.write(
        {
            "action": "gateway.start",
            "meta": {
                "version": __version__,
                "network_mode": settings.network_mode,
                "phone_home": settings.phone_home,
            },
        }
    )
    yield
    app.state.audit.write({"action": "gateway.stop", "meta": {"version": __version__}})


app = FastAPI(
    title="AirCode Gateway",
    version=__version__,
    description="Local OpenAI-compatible gateway. Never phones home.",
    lifespan=lifespan,
)


def _settings(request: Request) -> Settings:
    return request.app.state.settings


def _audit(request: Request) -> AuditLogger:
    return request.app.state.audit


def _ollama(request: Request) -> OllamaProxy:
    return request.app.state.ollama


def _rag(request: Request) -> RagStore:
    return request.app.state.rag


@app.get("/health")
async def health(request: Request) -> dict[str, Any]:
    settings = _settings(request)
    ollama_ok = await _ollama(request).health()
    return {
        "status": "ok",
        "version": __version__,
        "phone_home": settings.phone_home,
        "network_mode": settings.network_mode,
        "ollama": "up" if ollama_ok else "down",
    }


@app.get("/v1/models")
async def list_models(
    request: Request,
    _: str = Depends(require_token),
) -> Any:
    audit = _audit(request)
    try:
        data = await _ollama(request).list_models()
        audit.request(action="models.list", status=200)
        return data
    except PhoneHomeBlocked as e:
        audit.request(action="models.list", status=403, meta={"error": str(e)})
        raise HTTPException(status_code=403, detail=str(e)) from e
    except httpx.HTTPError as e:
        audit.request(action="models.list", status=502, meta={"error": str(e)})
        raise HTTPException(status_code=502, detail=f"ollama unreachable: {e}") from e


@app.post("/v1/chat/completions")
async def chat_completions(
    body: ChatCompletionRequest,
    request: Request,
    _: str = Depends(require_token),
) -> Any:
    if body.stream:
        raise HTTPException(status_code=400, detail="streaming not enabled in v0.1 gateway")
    audit = _audit(request)
    prompt = _prompt_preview(body.messages)
    payload = body.model_dump(exclude_none=True)
    try:
        data = await _ollama(request).chat_completions(payload)
        audit.request(
            action="chat.completions",
            model=body.model,
            status=200,
            prompt=prompt,
            meta={"messages": len(body.messages)},
        )
        return data
    except PhoneHomeBlocked as e:
        audit.request(action="chat.completions", model=body.model, status=403, meta={"error": str(e)})
        raise HTTPException(status_code=403, detail=str(e)) from e
    except httpx.HTTPError as e:
        audit.request(action="chat.completions", model=body.model, status=502, meta={"error": str(e)})
        raise HTTPException(status_code=502, detail=f"ollama error: {e}") from e


@app.post("/v1/embeddings")
async def embeddings(
    body: EmbeddingRequest,
    request: Request,
    _: str = Depends(require_token),
) -> Any:
    audit = _audit(request)
    try:
        data = await _ollama(request).embeddings(body.model_dump())
        audit.request(action="embeddings", model=body.model, status=200)
        return data
    except PhoneHomeBlocked as e:
        audit.request(action="embeddings", model=body.model, status=403, meta={"error": str(e)})
        raise HTTPException(status_code=403, detail=str(e)) from e
    except httpx.HTTPError as e:
        # GPU-free fallback: hash embeddings via RAG helper
        from aircode_gateway.rag import hash_embed

        texts = body.input if isinstance(body.input, list) else [body.input]
        data = {
            "object": "list",
            "data": [
                {"object": "embedding", "index": i, "embedding": hash_embed(t)}
                for i, t in enumerate(texts)
            ],
            "model": body.model,
            "aircode_fallback": "hash_embed",
        }
        audit.request(
            action="embeddings",
            model=body.model,
            status=200,
            meta={"fallback": "hash_embed", "ollama_error": str(e)},
        )
        return data


@app.post("/v1/rag/index")
async def rag_index(
    body: IndexRequest,
    request: Request,
    _: str = Depends(require_token),
) -> dict[str, Any]:
    n = _rag(request).index_documents(body.documents)
    _audit(request).request(
        action="rag.index",
        status=200,
        meta={"chunks": n, "docs": len(body.documents)},
    )
    return {"chunks": n}


@app.post("/v1/rag/search")
async def rag_search(
    body: SearchRequest,
    request: Request,
    _: str = Depends(require_token),
) -> dict[str, Any]:
    hits = _rag(request).search(body.query, top_k=body.top_k)
    _audit(request).request(
        action="rag.search",
        status=200,
        meta={"top_k": body.top_k, "hits": len(hits)},
        prompt=body.query if _settings(request).audit_full_prompts else None,
    )
    return {"hits": hits}


@app.get("/admin/audit/export")
async def audit_export(
    request: Request,
    _: str = Depends(require_token),
    n: int = 500,
) -> JSONResponse:
    rows = _audit(request).read_tail(n)
    _audit(request).request(action="admin.audit.export", status=200, meta={"n": len(rows)})
    return JSONResponse(rows)


@app.get("/admin/phone-home")
async def phone_home_status(request: Request, _: str = Depends(require_token)) -> dict[str, Any]:
    s = _settings(request)
    return {
        "phone_home": s.phone_home,
        "network_mode": s.network_mode,
        "rule": "never phone home on customer images",
        "ok": s.phone_home == 0,
    }


@app.get("/", response_class=PlainTextResponse)
async def root() -> str:
    return "AirCode Gateway — local only. See /health\n"


def create_app(
    *,
    audit_path: Path | None = None,
    rag_path: Path | None = None,
    api_token: str = "test-token",
    ollama_base: str = "http://127.0.0.1:11434",
    phone_home: int = 0,
    network_mode: str = "airgap",
) -> FastAPI:
    """Test helper: build an app with explicit settings (clears lru_cache)."""
    import os

    os.environ["AIRCODE_PHONE_HOME"] = str(phone_home)
    os.environ["AIRCODE_API_TOKEN"] = api_token
    os.environ["AIRCODE_OLLAMA_BASE"] = ollama_base
    os.environ["AIRCODE_NETWORK_MODE"] = network_mode
    if audit_path:
        os.environ["AIRCODE_AUDIT_PATH"] = str(audit_path)
    if rag_path:
        os.environ["AIRCODE_RAG_PATH"] = str(rag_path)
    get_settings.cache_clear()
    return app
