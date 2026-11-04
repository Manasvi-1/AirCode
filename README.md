# AirCode

**Air-gapped coding & docs AI that never phones home.**

[![CI](https://github.com/Manasvi-1/AirCode/actions/workflows/ci.yml/badge.svg)](https://github.com/Manasvi-1/AirCode/actions/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-2.2.0-0B3D2E)](VERSION)
[![License](https://img.shields.io/badge/license-Proprietary-444444)](LICENSE)
[![Phone home](https://img.shields.io/badge/phone%20home-disabled-1B6B4A)](docs/never-phone-home.md)

Private monorepo for the AirCode appliance — offline coding completions, ask-the-codebase RAG, admin/audit, and signed update paths designed for regulated and air-gapped environments.

> **Marketing rule:** say “designed for air-gapped and regulated environments.”  
> Do **not** claim SOC 2, HIPAA, ISO, or similar unless independently attested.

| | |
|---|---|
| **Status** | Runnable software PoC (`v2.2.0`) |
| **Default stack** | Ubuntu 24.04 · Ollama · Code - OSS + Continue · LanceDB · FastAPI |
| **Sacred rule** | [`PHONE_HOME=0`](docs/never-phone-home.md) on customer images |
| **Decisions** | [`docs/DECISIONS-v2.md`](docs/DECISIONS-v2.md) |
| **Docs index** | [`docs/INDEX.md`](docs/INDEX.md) |
| **Live status** | [`docs/status/LIVE-STATUS.md`](docs/status/LIVE-STATUS.md) |
| **Research** | [`docs/research/`](docs/research/README.md) — low-cost strength playbook + BOM/model-tier tables |

---

## Quickstart (GPU-free)

```bash
git clone https://github.com/Manasvi-1/AirCode.git
cd AirCode
bash scripts/install-dev.sh
bash scripts/demo.sh                 # DEMO PASS (mock / GPU-free)
python3 scripts/check-readiness.py
make poc-up                          # Gateway + Admin + Desk Web (Ctrl+C stops)
```

Common targets (venv defaults to `/tmp/aircode-venv`):

```bash
make help
make install test demo ci-local VENV=/tmp/aircode-venv
```

Operator install: [`docs/INSTALL.md`](docs/INSTALL.md) · Demo: [`docs/DEMO.md`](docs/DEMO.md) · Real Ollama is founder/dev-tether only (never `ollama pull` on customer air-gap images).

---

## Architecture

```
Desk (Code - OSS + Continue, telemetry off) · Desk Web (static :8091)
        │  LAN · Bearer token
        ▼
Gateway (FastAPI)  — chat · RAG · agent apply · audit · readiness · probe
        ├── Ollama (or AIRCODE_DEMO_MOCK)
        └── LanceDB
Admin (static) → seats · model packs · network mode · audit export
Host target: Ubuntu 24.04 · LUKS · egress deny · PHONE_HOME=0
```

Details: [`docs/architecture.md`](docs/architecture.md) · Threat model: [`docs/threat-model.md`](docs/threat-model.md) · Air-gap updates: [`docs/airgap-updates.md`](docs/airgap-updates.md)

---

## Repository layout

| Path | Role |
|---|---|
| [`apps/gateway`](apps/gateway) | FastAPI gateway: chat, RAG, audit, agent apply, readiness |
| [`apps/desk`](apps/desk) | Continue / Desk config (telemetry off) |
| [`apps/desk-web`](apps/desk-web) | Minimal browser Desk (offline fonts; compose `:8091`) |
| [`apps/admin`](apps/admin) | Operator console |
| [`docs/`](docs/INDEX.md) | Product, security, ops, go-to-market |
| [`image/`](image/packer/README.md) | Rootfs overlay, harden/bake helpers, Packer notes |
| [`packages/`](packages/sbom/README.md) | Policy notes, proto notes, SBOM generator |
| [`scripts/`](scripts) | Demo, bake, harden, release, verify-update, model-pack verify, egress |
| [`fixtures/sample-repo`](fixtures/sample-repo) | Demo codebase for RAG |
| [`evals/`](evals/coding-tasks/README.md) | Offline coding / air-gap harness |
| [`models/packs`](models/packs/README.md) | Manifests only — **weights never in git** ([runbook](docs/operations/model-packs.md)) |

---

## Security

- Report vulnerabilities privately — see [`SECURITY.md`](SECURITY.md). Do not open public issues for exploits.
- Never-phone-home rule: [`docs/never-phone-home.md`](docs/never-phone-home.md)
- Security pack (questionnaire, IR, data handling): [`docs/security/`](docs/security/README.md)
- SBOM: `make sbom` or CI Syft artifact — [`packages/sbom/README.md`](packages/sbom/README.md)
- Secret scan: gitleaks in CI; local: `gitleaks detect --source .`

---

## Go-to-market & PoC

Design-partner materials live under [`docs/go-to-market/`](docs/go-to-market/README.md) (pitch, discovery script, ICP list, LOI outline — **counsel before send**).  
PoC one-pager: [`docs/poc-one-pager.md`](docs/poc-one-pager.md) · Ops runbook: [`docs/operations/poc-runbook.md`](docs/operations/poc-runbook.md)

Founder research (lean BOM / model tiers): [`docs/research/`](docs/research/README.md) · playbook [`docs/research/aircode-low-cost-strength-playbook.md`](docs/research/aircode-low-cost-strength-playbook.md)

---

## Development

```bash
make install VENV=/tmp/aircode-venv
make lint test phonehome-check readiness VENV=/tmp/aircode-venv
make bake sbom harden          # overlay tarball + SPDX + dry-run harden
bash scripts/make-release.sh   # offline software release tarball
```

Compose (optional local stack):

```bash
cp .env.example .env   # never commit .env
make up                # docker compose up -d --build
make logs
make down
```

Contribution norms: [`CONTRIBUTING.md`](CONTRIBUTING.md) · Conduct: [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md)

---

## License & status

- **License:** Proprietary — all rights reserved. See [`LICENSE`](LICENSE). Desk files with an explicit MIT header remain MIT.
- **Model weights:** not distributed in this repository; upstream model licenses apply separately.
- **Release:** `v2.2.0` on `main`. Changelog: [`CHANGELOG.md`](CHANGELOG.md).
- **Not in this repo yet:** production cosign root ceremony, full ISO Packer bake on metal, counsel-reviewed contracts.

---

## Maintainers

Bootstrap owner: [@Manasvi-1](https://github.com/Manasvi-1) — see [`CODEOWNERS`](.github/CODEOWNERS).
