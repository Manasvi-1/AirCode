# AirCode v1.0 — Scope Decisions

**Date:** 2026-11-04 (Asia/Calcutta)  
**Decider:** Manasvi (via agent execution — no further questions)

## In scope for v1.0 (funder demo + first PoC)

1. **Software monorepo** runnable via `make` / docker-compose on a founder or PoC host.
2. **Gateway** OpenAI-compatible API: chat (incl. stream), embeddings, RAG index/search, agent confirm-write, audit, seats, rate limits, never-phone-home.
3. **RAG-augmented chat** (`/v1/rag/chat`) for “ask the codebase” demo without requiring Desk UI polish.
4. **Demo mock mode** (`AIRCODE_DEMO_MOCK=1`) so funder demo works **without GPU/Ollama**.
5. **Desk Continue config** pointing at gateway; telemetry off.
6. **Admin static console** wired to gateway admin APIs.
7. **Signed offline updates** verify path (HMAC bootstrap + cosign-ready apply script).
8. **Egress deny script** (nftables dry-run) + image overlay `PHONE_HOME=0`.
9. **One-command demo** + install-dev script + sample fixture repo.
10. **Docs:** DEMO, INSTALL, architecture, threat model, never-phone-home, PoC one-pager, questionnaire outline, push guide (store).
11. **CI + GPU-free tests** all green.

## Explicitly out of v1.0 (honest deferrals)

| Deferred | Why |
|---|---|
| Full Ubuntu Packer/image bake + LUKS automation | Needs target hardware; keep stubs + docs |
| Real cosign keys in CI | Offline founder keys only; HMAC for tests |
| vLLM / multi-user concurrency | Ollama enough for PoC seats |
| OIDC / mTLS | v1 = bearer token + LAN guidance |
| JetBrains / mobile | Desk = Continue + Code - OSS path |
| SOC2/HIPAA claims | Never claim until audited |
| GitHub push / ConnectScm | Blocked — app does not see AirCode repo |
| Model weights in git | Manifests only |

## Demo bar (must pass)

1. `make test` green (GPU-free).
2. `scripts/demo.sh` completes offline-only path without Ollama.
3. With mock gateway: health → RAG index → ask codebase → audit export → phone-home ok.
4. Desk config + never-phone-home assertions hold.
