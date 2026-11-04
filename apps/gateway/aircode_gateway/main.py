"""AirCode Gateway — FastAPI entrypoint (v1.0)."""

from __future__ import annotations

import json
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import httpx
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, PlainTextResponse, StreamingResponse
from pydantic import BaseModel, Field

from aircode_gateway import __version__
from aircode_gateway.agent_policy import AgentPolicyError, apply_write, resolve_write_target
from aircode_gateway.audit import AuditLogger
from aircode_gateway.auth import require_token
from aircode_gateway.config import Settings, get_settings
from aircode_gateway.indexer import index_stats, read_documents
from aircode_gateway.metrics import Metrics
from aircode_gateway.mock_llm import mock_chat_completion, mock_models, mock_stream_bytes
from aircode_gateway.offline_media import (
    lint_repo_manifest,
    path_allowed,
    verify_model_pack,
    verify_update_bundle,
)
from aircode_gateway.ollama_proxy import OllamaProxy
from aircode_gateway.phonehome import DEFAULT_DENYLIST, PhoneHomeBlocked, assert_url_allowed
from aircode_gateway.rag import RagStore
from aircode_gateway.ratelimit import RateLimiter
from aircode_gateway.readiness import software_readiness
from aircode_gateway.seats import SeatStore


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


class IndexPathRequest(BaseModel):
    path: str = Field(..., description="Absolute path under AIRCODE_INDEX_ALLOW_ROOTS")
    max_files: int = 2000


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


class RagChatRequest(BaseModel):
    query: str
    model: str = "qwen2.5-coder:14b"
    top_k: int = 5
    stream: bool = False


class SeatCreate(BaseModel):
    name: str
    role: str = "developer"


class AgentApplyRequest(BaseModel):
    path: str = Field(..., description="Relative or absolute path under allowlisted roots")
    content: str
    confirm: bool = False


class ModelPackVerifyRequest(BaseModel):
    pack_dir: str = Field(..., description="Absolute pack directory under media allow roots")
    key_path: str | None = Field(default=None, description="Pinned root key (HMAC/cosign pub)")
    require_sig: bool = True
    allow_placeholders: bool = False
    dry_apply: bool = Field(
        default=False,
        description="If true after verify ok, record audited dry-apply (no weight install)",
    )


class UpdateVerifyRequest(BaseModel):
    bundle_path: str
    sig_path: str | None = None
    key_path: str
    dry_apply: bool = False


def _prompt_preview(messages: list[dict[str, Any]]) -> str:
    parts = []
    for m in messages:
        parts.append(f"{m.get('role', '?')}:{m.get('content', '')}")
    return "\n".join(parts)


def _path_allowed(target: Path, roots: list[Path]) -> bool:
    if not roots:
        return False
    resolved = target.resolve()
    for root in roots:
        try:
            resolved.relative_to(root)
            return True
        except ValueError:
            continue
    return False


def _format_rag_context(hits: list[dict[str, Any]]) -> str:
    blocks = []
    for h in hits:
        path = h.get("path") or "?"
        text = (h.get("text") or "").strip()
        blocks.append(f"[{path}]\n{text}")
    return "\n\n---\n\n".join(blocks)


def _citations(hits: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out = []
    for h in hits:
        out.append(
            {
                "path": h.get("path"),
                "chunk_id": h.get("chunk_id"),
                "score": h.get("score"),
                "snippet": ((h.get("text") or "")[:160]),
            }
        )
    return out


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
    app.state.seats = SeatStore(settings.seats_path)
    app.state.limiter = RateLimiter(limit=settings.rate_limit_per_min, window_s=60.0)
    app.state.metrics = Metrics()
    app.state.audit.write(
        {
            "action": "gateway.start",
            "meta": {
                "version": __version__,
                "network_mode": settings.network_mode,
                "phone_home": settings.phone_home,
                "demo_mock": settings.demo_mock,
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


def _setup_cors() -> None:
    settings = Settings()
    origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
    if origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=origins,
            allow_credentials=False,
            allow_methods=["GET", "POST"],
            allow_headers=["Authorization", "Content-Type"],
        )


_setup_cors()


@app.middleware("http")
async def security_and_limits(request: Request, call_next):  # noqa: ANN001
    # Body size guard (Content-Length when present)
    cl = request.headers.get("content-length")
    settings: Settings | None = getattr(request.app.state, "settings", None)
    max_body = settings.max_body_bytes if settings else 2_000_000
    if cl is not None:
        try:
            if int(cl) > max_body:
                return JSONResponse({"detail": "request body too large"}, status_code=413)
        except ValueError:
            pass

    path = request.url.path
    if path not in {"/", "/health", "/docs", "/openapi.json", "/redoc"}:
        auth = request.headers.get("authorization") or ""
        key = auth if auth else (request.client.host if request.client else "anon")
        limiter: RateLimiter | None = getattr(request.app.state, "limiter", None)
        if limiter is not None and not limiter.allow(key):
            metrics: Metrics | None = getattr(request.app.state, "metrics", None)
            if metrics:
                metrics.incr("errors_4xx")
            return JSONResponse({"detail": "rate limit exceeded"}, status_code=429)

    metrics = getattr(request.app.state, "metrics", None)
    if metrics:
        metrics.incr("requests")

    import uuid

    req_id = request.headers.get("x-request-id") or uuid.uuid4().hex[:16]
    response = await call_next(request)
    response.headers["X-Request-Id"] = req_id
    response.headers["X-AirCode-Phone-Home"] = "0"
    response.headers["X-AirCode-Version"] = __version__
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Frame-Options"] = "DENY"
    if metrics and response.status_code >= 500:
        metrics.incr("errors_5xx")
    elif metrics and 400 <= response.status_code < 500:
        metrics.incr("errors_4xx")
    return response


def _settings(request: Request) -> Settings:
    return request.app.state.settings


def _audit(request: Request) -> AuditLogger:
    return request.app.state.audit


def _ollama(request: Request) -> OllamaProxy:
    return request.app.state.ollama


def _rag(request: Request) -> RagStore:
    return request.app.state.rag


def _seats(request: Request) -> SeatStore:
    return request.app.state.seats


def _metrics(request: Request) -> Metrics:
    return request.app.state.metrics


@app.get("/health")
async def health(request: Request) -> dict[str, Any]:
    settings = _settings(request)
    if settings.demo_mock:
        ollama_status = "mock"
    else:
        ollama_ok = await _ollama(request).health()
        ollama_status = "up" if ollama_ok else "down"
    return {
        "status": "ok",
        "version": __version__,
        "phone_home": settings.phone_home,
        "network_mode": settings.network_mode,
        "demo_mock": settings.demo_mock,
        "ollama": ollama_status,
    }


@app.get("/v1/models")
async def list_models(
    request: Request,
    _: str = Depends(require_token),
) -> Any:
    audit = _audit(request)
    settings = _settings(request)
    if settings.demo_mock:
        data = mock_models()
        audit.request(action="models.list", status=200, meta={"mock": True})
        return data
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
    audit = _audit(request)
    metrics = _metrics(request)
    settings = _settings(request)
    prompt = _prompt_preview(body.messages)
    payload = body.model_dump(exclude_none=True)
    metrics.incr("chat")
    try:
        if settings.demo_mock:
            data = mock_chat_completion(model=body.model, messages=body.messages)
            metrics.incr("mock_replies")
            audit.request(
                action="chat.completions",
                model=body.model,
                status=200,
                prompt=prompt,
                meta={"messages": len(body.messages), "mock": True},
            )
            if body.stream:
                content = data["choices"][0]["message"]["content"]
                return StreamingResponse(mock_stream_bytes(content), media_type="text/event-stream")
            return data

        if body.stream:
            audit.request(
                action="chat.completions",
                model=body.model,
                status=200,
                prompt=prompt,
                meta={"messages": len(body.messages), "stream": True},
            )

            async def _gen():
                async for chunk in _ollama(request).chat_completions_stream(payload):
                    yield chunk

            return StreamingResponse(_gen(), media_type="text/event-stream")

        data = await _ollama(request).chat_completions(payload)
        audit.request(
            action="chat.completions",
            model=body.model,
            status=200,
            prompt=prompt,
            meta={"messages": len(body.messages), "stream": False},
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
    settings = _settings(request)
    from aircode_gateway.rag import hash_embed

    if settings.demo_mock:
        texts = body.input if isinstance(body.input, list) else [body.input]
        data = {
            "object": "list",
            "data": [
                {"object": "embedding", "index": i, "embedding": hash_embed(t)}
                for i, t in enumerate(texts)
            ],
            "model": body.model,
            "aircode_mock": True,
        }
        audit.request(action="embeddings", model=body.model, status=200, meta={"mock": True})
        return data
    try:
        data = await _ollama(request).embeddings(body.model_dump())
        audit.request(action="embeddings", model=body.model, status=200)
        return data
    except PhoneHomeBlocked as e:
        audit.request(action="embeddings", model=body.model, status=403, meta={"error": str(e)})
        raise HTTPException(status_code=403, detail=str(e)) from e
    except httpx.HTTPError as e:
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
    _metrics(request).incr("rag_index")
    _audit(request).request(
        action="rag.index",
        status=200,
        meta={"chunks": n, "docs": len(body.documents)},
    )
    return {"chunks": n}


@app.post("/v1/rag/index-path")
async def rag_index_path(
    body: IndexPathRequest,
    request: Request,
    _: str = Depends(require_token),
) -> dict[str, Any]:
    settings = _settings(request)
    roots = settings.allow_roots()
    target = Path(body.path)
    if not _path_allowed(target, roots):
        raise HTTPException(
            status_code=403,
            detail="path not under AIRCODE_INDEX_ALLOW_ROOTS (set allowlist on appliance)",
        )
    if not target.is_dir():
        raise HTTPException(status_code=400, detail="path must be a directory")
    docs = read_documents(target, max_files=body.max_files)
    n = _rag(request).index_documents(docs)
    stats = index_stats(docs)
    _metrics(request).incr("rag_index")
    _audit(request).request(
        action="rag.index_path",
        status=200,
        meta={"chunks": n, **stats, "path": str(target.resolve())},
    )
    return {"chunks": n, **stats}


@app.post("/v1/rag/search")
async def rag_search(
    body: SearchRequest,
    request: Request,
    _: str = Depends(require_token),
) -> dict[str, Any]:
    hits = _rag(request).search(body.query, top_k=body.top_k)
    _metrics(request).incr("rag_search")
    _audit(request).request(
        action="rag.search",
        status=200,
        meta={"top_k": body.top_k, "hits": len(hits)},
        prompt=body.query if _settings(request).audit_full_prompts else None,
    )
    return {"hits": hits}


@app.post("/v1/rag/chat")
async def rag_chat(
    body: RagChatRequest,
    request: Request,
    _: str = Depends(require_token),
) -> Any:
    """Ask-the-codebase: retrieve local chunks, then chat (mock or Ollama)."""
    settings = _settings(request)
    hits = _rag(request).search(body.query, top_k=body.top_k)
    _metrics(request).incr("rag_search")
    context = _format_rag_context(hits)
    messages = [
        {
            "role": "system",
            "content": (
                "You are AirCode, an air-gapped coding assistant. "
                "Answer using only the provided repository context. Cite file paths. "
                "Never suggest calling external APIs or phoning home."
            ),
        },
        {
            "role": "user",
            "content": f"Context:\n{context or '(no hits)'}\n\nQuestion: {body.query}",
        },
    ]
    _metrics(request).incr("chat")
    if settings.demo_mock:
        blocks = [f"{h.get('path')}: {(h.get('text') or '')[:80]}" for h in hits]
        data = mock_chat_completion(model=body.model, messages=messages, context_blocks=blocks)
        _metrics(request).incr("mock_replies")
        _audit(request).request(
            action="rag.chat",
            model=body.model,
            status=200,
            meta={"hits": len(hits), "mock": True},
            prompt=body.query if settings.audit_full_prompts else None,
        )
        data["aircode_rag_hits"] = len(hits)
        data["citations"] = _citations(hits)
        return data

    payload = {
        "model": body.model,
        "messages": messages,
        "temperature": 0.2,
        "stream": False,
    }
    try:
        data = await _ollama(request).chat_completions(payload)
        _audit(request).request(
            action="rag.chat",
            model=body.model,
            status=200,
            meta={"hits": len(hits)},
            prompt=body.query if settings.audit_full_prompts else None,
        )
        if isinstance(data, dict):
            data["aircode_rag_hits"] = len(hits)
            data["citations"] = _citations(hits)
        return data
    except httpx.HTTPError as e:
        raise HTTPException(status_code=502, detail=f"ollama error: {e}") from e


@app.post("/v1/agent/apply")
async def agent_apply(
    body: AgentApplyRequest,
    request: Request,
    _: str = Depends(require_token),
) -> dict[str, Any]:
    settings = _settings(request)
    if not settings.agent_writes_enabled:
        raise HTTPException(status_code=403, detail="agent writes disabled by admin policy")
    try:
        target = resolve_write_target(
            body.path,
            allow_roots=settings.allow_roots(),
            max_bytes=settings.agent_max_write_bytes,
            content=body.content,
        )
        apply_write(path=target, content=body.content, confirm=body.confirm)
    except AgentPolicyError as e:
        _audit(request).request(
            action="agent.apply",
            status=400,
            meta={"error": str(e), "path": body.path, "confirm": body.confirm},
        )
        raise HTTPException(status_code=400, detail=str(e)) from e
    _metrics(request).incr("agent_apply")
    _audit(request).request(
        action="agent.apply",
        status=200,
        meta={"path": str(target), "bytes": len(body.content.encode("utf-8"))},
    )
    return {"ok": True, "path": str(target)}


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
        "demo_mock": s.demo_mock,
    }


@app.get("/admin/network")
async def admin_network(request: Request, _: str = Depends(require_token)) -> dict[str, Any]:
    s = _settings(request)
    return {
        "mode": s.network_mode,
        "phone_home": s.phone_home,
        "modes": {
            "airgap": "No default route; LAN only; signed USB updates",
            "allowlisted_sync": "Customer proxy for signed update manifests only",
            "dev_tether": "Founder build machines only — not shipped",
        },
        "egress_policy": "deny vendor/founder destinations; see docs/never-phone-home.md",
    }


@app.get("/admin/models")
async def admin_models(request: Request, _: str = Depends(require_token)) -> dict[str, Any]:
    s = _settings(request)
    manifest: dict[str, Any] | None = None
    manifest_lint: dict[str, Any] | None = None
    if s.model_pack_manifest.exists():
        manifest = json.loads(s.model_pack_manifest.read_text(encoding="utf-8"))
        manifest_lint = lint_repo_manifest(s.model_pack_manifest)
    runtime: dict[str, Any] | None = None
    if s.demo_mock:
        runtime = mock_models()
    else:
        try:
            runtime = await _ollama(request).list_models()
        except (httpx.HTTPError, PhoneHomeBlocked):
            runtime = None
    return {
        "pack_manifest": manifest,
        "manifest_lint": manifest_lint,
        "runtime": runtime,
        "ollama_base": s.ollama_base,
        "weights_in_git": False,
        "demo_mock": s.demo_mock,
        "media_allow_roots": [str(p) for p in s.media_roots()],
    }


@app.post("/admin/model-packs/verify")
async def admin_model_pack_verify(
    body: ModelPackVerifyRequest,
    request: Request,
    _: str = Depends(require_token),
) -> dict[str, Any]:
    """Verify signed offline model pack under media allow roots. Never network."""
    s = _settings(request)
    pack_dir = Path(body.pack_dir)
    roots = s.media_roots()
    if not path_allowed(pack_dir, roots):
        _audit(request).request(
            action="admin.model_pack.verify",
            status=403,
            meta={"path": body.pack_dir, "reason": "not_allowlisted"},
        )
        raise HTTPException(status_code=403, detail="pack_dir not under AIRCODE_MEDIA_ALLOW_ROOTS")
    key: Path | None = None
    if body.key_path:
        key = Path(body.key_path)
        key_ok = path_allowed(key, roots) or key.parent.resolve() == pack_dir.resolve()
        if not key_ok:
            raise HTTPException(status_code=403, detail="key_path not under media allow roots")
        if not key.is_file():
            raise HTTPException(status_code=400, detail="key_path not found")
    elif body.require_sig:
        raise HTTPException(status_code=400, detail="key_path required when require_sig=true")

    report = verify_model_pack(
        pack_dir,
        key=key,
        require_sig=body.require_sig,
        allow_placeholders=body.allow_placeholders,
    )
    status = 200 if report.get("ok") else 400
    meta: dict[str, Any] = {
        "ok": report.get("ok"),
        "pack_dir": str(pack_dir),
        "require_sig": body.require_sig,
        "dry_apply": body.dry_apply,
    }
    if body.dry_apply and report.get("ok"):
        meta["apply"] = "dry-run-recorded"
        report["apply"] = {
            "mode": "dry-run",
            "installed": False,
            "note": "Weights not copied; customer apply is environment-specific (see model-packs.md)",
        }
    _audit(request).request(action="admin.model_pack.verify", status=status, meta=meta)
    if not report.get("ok"):
        raise HTTPException(status_code=400, detail=report)
    return report


@app.post("/admin/updates/verify")
async def admin_update_verify(
    body: UpdateVerifyRequest,
    request: Request,
    _: str = Depends(require_token),
) -> dict[str, Any]:
    """Verify signed offline update bundle. Refuses unsigned. Never network."""
    s = _settings(request)
    roots = s.media_roots()
    bundle = Path(body.bundle_path)
    sig = Path(body.sig_path) if body.sig_path else Path(str(bundle) + ".sig")
    key = Path(body.key_path)
    for label, p in (("bundle", bundle), ("sig", sig), ("key", key)):
        if not path_allowed(p, roots) and not path_allowed(p.parent, roots):
            raise HTTPException(status_code=403, detail=f"{label} path not under media allow roots")
        if not p.is_file():
            raise HTTPException(status_code=400, detail=f"{label} not found: {p}")
    if not sig.is_file():
        _audit(request).request(
            action="admin.update.verify",
            status=400,
            meta={"reason": "unsigned", "bundle": str(bundle)},
        )
        raise HTTPException(status_code=400, detail="refusing unsigned update (missing .sig)")

    report = verify_update_bundle(bundle, sig=sig, key=key)
    status = 200 if report.get("ok") else 400
    meta = {"ok": report.get("ok"), "bundle": str(bundle), "dry_apply": body.dry_apply}
    if body.dry_apply and report.get("ok"):
        meta["apply"] = "dry-run-recorded"
        report["apply"] = {
            "mode": "dry-run",
            "installed": False,
            "note": "Extract/install is environment-specific (see airgap-updates.md)",
        }
    _audit(request).request(action="admin.update.verify", status=status, meta=meta)
    if not report.get("ok"):
        raise HTTPException(status_code=400, detail=report)
    return report


@app.get("/admin/seats")
async def admin_list_seats(request: Request, _: str = Depends(require_token)) -> dict[str, Any]:
    seats = _seats(request).list_seats()
    return {"seats": seats, "active": sum(1 for s in seats if s.get("active"))}


@app.post("/admin/seats")
async def admin_add_seat(
    body: SeatCreate,
    request: Request,
    _: str = Depends(require_token),
) -> dict[str, Any]:
    seat = _seats(request).add_seat(body.name, body.role)
    _audit(request).request(action="admin.seats.add", status=200, meta={"id": seat["id"]})
    return seat


@app.post("/admin/seats/{seat_id}/deactivate")
async def admin_deactivate_seat(
    seat_id: str,
    request: Request,
    _: str = Depends(require_token),
) -> dict[str, Any]:
    ok = _seats(request).deactivate(seat_id)
    if not ok:
        raise HTTPException(status_code=404, detail="seat not found")
    _audit(request).request(action="admin.seats.deactivate", status=200, meta={"id": seat_id})
    return {"ok": True, "id": seat_id}


@app.get("/admin/status")
async def admin_status(request: Request, _: str = Depends(require_token)) -> dict[str, Any]:
    s = _settings(request)
    if s.demo_mock:
        ollama_status = "mock"
    else:
        ollama_ok = await _ollama(request).health()
        ollama_status = "up" if ollama_ok else "down"
    seats = _seats(request).list_seats()
    return {
        "version": __version__,
        "phone_home": s.phone_home,
        "network_mode": s.network_mode,
        "demo_mock": s.demo_mock,
        "ollama": ollama_status,
        "seats_active": sum(1 for x in seats if x.get("active")),
        "audit_path": str(s.audit_path),
        "rag_path": str(s.rag_path),
        "metrics": _metrics(request).snapshot(),
    }


@app.get("/admin/metrics")
async def admin_metrics(request: Request, _: str = Depends(require_token)) -> dict[str, Any]:
    return _metrics(request).snapshot()


@app.get("/admin/policy")
async def admin_policy(request: Request, _: str = Depends(require_token)) -> dict[str, Any]:
    s = _settings(request)
    return {
        "phone_home": s.phone_home,
        "network_mode": s.network_mode,
        "agent_writes_enabled": s.agent_writes_enabled,
        "terminal_tools_enabled": s.terminal_tools_enabled,
        "demo_mock": s.demo_mock,
        "rate_limit_per_min": s.rate_limit_per_min,
        "tls_configured": bool(s.tls_cert and s.tls_key),
    }


@app.get("/admin/readiness")
async def admin_readiness(request: Request, _: str = Depends(require_token)) -> dict[str, Any]:
    """Software PoC/funder readiness (not hardware certification)."""
    data = software_readiness()
    data["runtime"] = {
        "phone_home": _settings(request).phone_home,
        "network_mode": _settings(request).network_mode,
        "demo_mock": _settings(request).demo_mock,
        "metrics": _metrics(request).snapshot(),
    }
    _audit(request).request(action="admin.readiness", status=200, meta={"ok": data["software_complete"]})
    return data


@app.get("/admin/security/phone-home-probe")
async def phone_home_probe(request: Request, _: str = Depends(require_token)) -> dict[str, Any]:
    """Dramatic proof: every denylist host is refused in airgap + PHONE_HOME=0."""
    s = _settings(request)
    probes = []
    for host in sorted(DEFAULT_DENYLIST):
        blocked = False
        err = None
        try:
            assert_url_allowed(
                f"https://{host}/v1",
                phone_home=s.phone_home,
                network_mode=s.network_mode,
            )
        except PhoneHomeBlocked as e:
            blocked = True
            err = str(e)
        probes.append({"host": host, "blocked": blocked, "detail": err})
    all_blocked = all(p["blocked"] for p in probes) and s.phone_home == 0
    _audit(request).request(
        action="admin.security.phone_home_probe",
        status=200 if all_blocked else 409,
        meta={"all_blocked": all_blocked, "n": len(probes)},
    )
    return {
        "all_blocked": all_blocked,
        "phone_home": s.phone_home,
        "network_mode": s.network_mode,
        "probes": probes,
        "verdict": "UNREJECTABLE" if all_blocked else "FAIL",
    }


@app.get("/health/deep")
async def health_deep(request: Request) -> dict[str, Any]:
    """Unauthenticated deep health for demos (no secrets)."""
    s = _settings(request)
    return {
        "status": "ok",
        "version": __version__,
        "phone_home": s.phone_home,
        "network_mode": s.network_mode,
        "demo_mock": s.demo_mock,
        "never_phone_home": s.phone_home == 0,
        "desk_web": True,
    }


@app.get("/", response_class=PlainTextResponse)
async def root() -> str:
    return f"AirCode Gateway {__version__} — local only. See /health\n"


def create_app(
    *,
    audit_path: Path | None = None,
    rag_path: Path | None = None,
    seats_path: Path | None = None,
    api_token: str = "test-token",
    ollama_base: str = "http://127.0.0.1:11434",
    phone_home: int = 0,
    network_mode: str = "airgap",
    index_allow_roots: str = "",
    demo_mock: bool = False,
) -> FastAPI:
    """Test helper: build an app with explicit settings (clears lru_cache)."""
    import os

    os.environ["AIRCODE_PHONE_HOME"] = str(phone_home)
    os.environ["AIRCODE_API_TOKEN"] = api_token
    os.environ["AIRCODE_OLLAMA_BASE"] = ollama_base
    os.environ["AIRCODE_NETWORK_MODE"] = network_mode
    os.environ["AIRCODE_INDEX_ALLOW_ROOTS"] = index_allow_roots
    os.environ["AIRCODE_DEMO_MOCK"] = "1" if demo_mock else "0"
    if audit_path:
        os.environ["AIRCODE_AUDIT_PATH"] = str(audit_path)
    if rag_path:
        os.environ["AIRCODE_RAG_PATH"] = str(rag_path)
    if seats_path:
        os.environ["AIRCODE_SEATS_PATH"] = str(seats_path)
    get_settings.cache_clear()
    return app
