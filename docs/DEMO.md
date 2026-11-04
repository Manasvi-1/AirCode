# AirCode v2.2 — Demo Script (~10–12 min)

**Mode:** Funder / design-partner software demo  
**Default:** GPU-free mock (`AIRCODE_DEMO_MOCK=1`). Swap to real Ollama when hardware is ready.  
**Do not claim** SOC 2 / HIPAA / ISO. Say “designed for air-gapped and regulated environments.”

## One command (mock)

```bash
cd /path/to/AirCode
bash scripts/install-dev.sh          # once
bash scripts/demo.sh                 # DEMO PASS expected
```

`demo.sh` runs readiness → unit tests → air-gap harness → mock gateway → RAG index/chat with **citations** → phone-home + probe + deep health → Admin/Desk static smoke, then prints the real-Ollama commands (not executed).

## Full UI stack without Docker

```bash
make poc-up    # or: bash scripts/poc-stack.sh
# Gateway http://127.0.0.1:8080
# Admin   http://127.0.0.1:8090   (token: dev-token)
# Desk Web http://127.0.0.1:8091
# Ctrl+C stops all
```

## Manual beat sheet

1. **Promise:** Air-gapped coding & docs AI that never phones home.
2. **Health:** `curl http://127.0.0.1:8080/health` → `phone_home: 0`, `network_mode: airgap`.
3. **Index:** Fixture repo `fixtures/sample-repo` via `/v1/rag/index-path`.
4. **Ask codebase:** `/v1/rag/chat` — citations present.
5. **Probe:** `/admin/security/phone-home-probe` — denylist refuse proof.
6. **Admin / Desk Web:** status, readiness, audit export; Desk ask + probe.
7. **Air-gap proof (hardware demo):** unplug NIC / no default route; repeat against real Ollama.

## Real model (founder GPU host)

```bash
# Dev tether only — never ollama pull on customer air-gap images
AIRCODE_DEV_TETHER=1 bash scripts/fetch-model-pack.sh
# or: ollama pull qwen2.5-coder:14b && ollama pull nomic-embed-text

AIRCODE_DEMO_MOCK=0 AIRCODE_OLLAMA_BASE=http://127.0.0.1:11434 \
  AIRCODE_API_TOKEN=dev-token bash scripts/run-gateway.sh

# Or full stack:
AIRCODE_DEMO_MOCK=0 bash scripts/poc-stack.sh
```

Point Continue `apiBase` at `http://127.0.0.1:8080/v1` (see `apps/desk/continue/config.json`).  
Customer cages: signed USB model packs only — [`operations/model-packs.md`](operations/model-packs.md).

## Docker Compose (optional)

```bash
cp .env.example .env
docker compose up -d --build
```

Requires Docker. Prefer `make poc-up` when Docker is unavailable.
