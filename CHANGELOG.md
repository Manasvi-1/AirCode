# Changelog

## Unreleased

## 2.3.0 — 2026-11-11

Portfolio / PoC wrap — no new product surface.

- README polished for honest pre-production portfolio read
- `docs/status/PORTFOLIO-WRAP.md` — shipped vs deferred + GitHub About text
- Tag `v2.3.0-portfolio` on release tip

## 2.2.1 — 2026-11-04

Admin offline media verify (CISO trust theater; still no weights in git).

- `POST /admin/model-packs/verify` · `POST /admin/updates/verify` — allowlisted paths, refuse unsigned, optional dry-apply audit
- Admin UI: offline media verify panel
- `scripts/ollama-smoke.sh` — real Ollama path or clean SKIP when daemon absent
- `AIRCODE_MEDIA_ALLOW_ROOTS` (defaults to index allow roots)

## 2.2.0 — 2026-11-04

Runnable PoC stack release (still no weights in git; metal/counsel founder-owned).

- `scripts/poc-stack.sh` / `make poc-up` — Docker-free Gateway + Admin + Desk Web
- `scripts/demo.sh` expanded: citations assert, phone-home probe, deep health, readiness, Admin/Desk smoke, documented real Ollama path
- Default local token aligned to `dev-token`; CORS includes Desk Web `:8091`
- Admin console: probe denylist + deep health actions
- INSTALL / DEMO docs updated for end-to-end mock + Ollama paths

## 2.1.1 — 2026-11-04

Desk web + gateway probe/citations patch (offline-safe).

- `GET /admin/security/phone-home-probe` — denylist refuse proof for demos
- `GET /health/deep` — unauthenticated deep health (no secrets)
- `/v1/rag/chat` response includes structured `citations`
- `apps/desk-web/` — minimal browser Desk (system fonts only; no required CDN)
- Compose `desk-web` on `:8091`; proto + GPU-free tests

## 2.1.0 — 2026-11-04

Offline model-pack delivery path (manifests + verify tooling; **no weights in git**).

- `docs/operations/model-packs.md` — founder Ollama tether, USB pack layout, air-gap apply, license caution
- `scripts/verify-model-pack.py` — offline sha256 + optional HMAC `pack.sig` (no network)
- `scripts/fetch-model-pack.sh` — **founder/`AIRCODE_DEV_TETHER=1` only**; wraps `ollama pull`
- Extended `models/packs/*.manifest.json` schema (`ollama_tag`, `license_class`, `redistributable`, …)
- GPU-free fixture tests; `make model-pack-verify`; readiness + CI wiring

## 2.0.0 — 2026-11-05

Complete software PoC + funder release (metal / counsel still founder-owned).

- Go-to-market pack: pitch, LOI, discovery, ICP CSV, demo video script, funder checklist
- Security pack v2: questionnaire, data handling, IR outline, air-gap proof template
- Ops: PoC runbook, support boundaries, docs INDEX
- `/admin/readiness`, `scripts/check-readiness.py`, `scripts/make-release.sh`
- DECISIONS-v2; tag v2.0.0

## 1.1.0 — 2026-11-05

Full software appliance kit (still no GitHub push / no physical ISO bake on agent).

- Rootfs bake tarball (`scripts/bake-rootfs.sh`) + host harden dry-run
- Overlay: systemd unit, sysctl, disable-phone-home service list
- Packer HCL docs template; optional LAN TLS cert generator
- SBOM generator (`packages/sbom/generate.py`); desk config installer
- Compose profiles (`ollama` optional); `/admin/policy`; request-id headers
- HMAC root key helper for offline update signing tests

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
