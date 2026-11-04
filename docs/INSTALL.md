# AirCode — Install (dev / PoC host)

**Version:** 2.2.0

## Requirements

- Linux or macOS founder machine (Ubuntu 24.04 preferred for appliance path)
- Python 3.11+ (`python3-venv` on Debian/Ubuntu)
- Optional: Docker + Ollama + NVIDIA GPU for real inference
- Optional: `rsync` for `make release` / release-pack tests

## Quick install (GPU-free)

```bash
cd /path/to/AirCode
bash scripts/install-dev.sh          # venv at /tmp/aircode-venv by default
make test VENV=/tmp/aircode-venv     # 71 tests expected (gateway+image+evals)
bash scripts/demo.sh                 # DEMO PASS — mock, no GPU
```

Default local API token: **`dev-token`** (gateway, Admin, Desk Web, Continue sample). Change before any shared host.

## Run gateway

```bash
# Mock (default in run-gateway.sh)
bash scripts/run-gateway.sh

# Real Ollama (founder/dev tether — not for customer air-gap images)
AIRCODE_DEV_TETHER=1 bash scripts/fetch-model-pack.sh
# or: ollama pull qwen2.5-coder:14b && ollama pull nomic-embed-text
AIRCODE_DEMO_MOCK=0 AIRCODE_OLLAMA_BASE=http://127.0.0.1:11434 bash scripts/run-gateway.sh
```

Customer air-gap hosts apply signed USB model packs only — see [`docs/operations/model-packs.md`](operations/model-packs.md). Never `ollama pull` / curl public model hosts from a cage image.

## PoC UI stack (no Docker)

```bash
make poc-up
# Gateway http://127.0.0.1:8080
# Admin   http://127.0.0.1:8090
# Desk Web http://127.0.0.1:8091
# Ctrl+C stops all three
```

Desk Web: Connect → Index `fixtures/sample-repo` (allowlisted) → Ask → Phone-home probe.  
Admin: readiness, probe denylist, audit export, seats, models.

## Docker Compose (optional)

```bash
cp .env.example .env
docker compose up -d --build
```

Admin static UI: `http://127.0.0.1:8090` · Desk Web: `http://127.0.0.1:8091`

## Desk (IDE)

```bash
bash scripts/install-desk-config.sh  # writes ~/.continue/config.aircode.json unless FORCE=1
```

Or copy `apps/desk/continue/config.json` → `~/.continue/config.json` (merge).  
`ALLOW_ANONYMOUS_TELEMETRY` must remain false; `apiBase` must be the local gateway.

## Air-gap hardening (PoC cage)

```bash
EGRESS_DENY_DRY_RUN=1 bash scripts/egress-deny.sh   # review
# As root on appliance (careful): bash scripts/egress-deny.sh
```

## Updates

```bash
AIRCODE_UPDATE_DRY_RUN=1 AIRCODE_ROOT_PUBKEY=/path/to/key \
  bash scripts/apply-update.sh /media/aircode-update.tar
```

See `docs/airgap-updates.md` and `docs/DECISIONS-v2.md`.
