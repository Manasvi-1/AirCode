# Changelog

## Unreleased

- GitHub: `Manasvi-1/AirCode` `main` + tag `v2.0.0` @ `a8cb566`
- ICP: 30 EXAMPLE fill rows + `icp-fill-guide.md`
- `founder-hardware-path-14-day.md` — post-v2 execution checklist (no lawyer/metal required to start)
- Repo professionalism pass: README hero/badges/quickstart, CONTRIBUTING, CODE_OF_CONDUCT,
  SECURITY/LICENSE polish, docs INDEX, `.editorconfig` / `.gitattributes` / `.gitleaks.toml`,
  Dependabot, CI gitleaks via CLI (contents:read), single `.github/CODEOWNERS`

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
