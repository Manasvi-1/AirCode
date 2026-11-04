# Changelog

## 1.0.0 — 2026-11-04

Demo-ready software MVP (funder + first PoC).

- RAG-augmented `/v1/rag/chat` ask-the-codebase flow
- `AIRCODE_DEMO_MOCK` GPU-free mock LLM for demos without Ollama
- Admin metrics, security headers, body size limit, CORS allowlist
- `scripts/demo.sh`, `install-dev.sh`, `run-gateway.sh`
- Fixture sample repo under `fixtures/sample-repo/`
- Docs: DEMO, INSTALL, DECISIONS-v1, PoC one-pager
- Tests expanded; CI runs eval harness offline

## 0.3.0

Signed update verify (HMAC), rate limits, agent confirm-write, airgap-demo harness.

## 0.2.0

index-path, SSE streaming, Admin seats/network/models, egress-deny.

## 0.1.0

Initial monorepo: gateway, audit, RAG, Desk config, CI, compose.
