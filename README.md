# AirCode

**Air-gapped coding & docs AI that never phones home.**

[![CI](https://github.com/Manasvi-1/AirCode/actions/workflows/ci.yml/badge.svg)](https://github.com/Manasvi-1/AirCode/actions/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-2.3.0-0B3D2E)](VERSION)
[![License](https://img.shields.io/badge/license-Proprietary-444444)](LICENSE)
[![Phone home](https://img.shields.io/badge/phone%20home-disabled-1B6B4A)](docs/never-phone-home.md)

A **complete software PoC** for an offline coding & docs appliance: local Gateway (chat + RAG + audit), Desk / Desk Web, Admin, signed offline update & model-pack verify paths, and CI that refuses phone-home regressions.

Built for regulated teams that already banned cloud coding agents. **Pre-production** — designed for air-gapped environments; **not** SOC 2 / HIPAA / ISO certified.

| | |
|---|---|
| **Status** | Portfolio / design-partner software PoC (`v2.3.0`) |
| **Prove it** | `bash scripts/demo.sh` → **DEMO PASS** (GPU-free mock) |
| **Stack** | FastAPI · LanceDB · Ollama (optional) · Code - OSS + Continue · static Admin/Desk Web |
| **Sacred rule** | [`PHONE_HOME=0`](docs/never-phone-home.md) on customer images |
| **Wrap-up** | [`docs/status/PORTFOLIO-WRAP.md`](docs/status/PORTFOLIO-WRAP.md) — what shipped vs deliberately deferred |
| **Docs** | [`docs/INDEX.md`](docs/INDEX.md) · [`LIVE-STATUS`](docs/status/LIVE-STATUS.md) · [`DECISIONS-v2`](docs/DECISIONS-v2.md) |

---

## Quickstart (GPU-free)

```bash
git clone https://github.com/Manasvi-1/AirCode.git && cd AirCode
bash scripts/install-dev.sh
bash scripts/demo.sh          # DEMO PASS — mock LLM, no GPU
make poc-up                   # Gateway :8080 · Admin :8090 · Desk Web :8091
```

```bash
make help
make test VENV=/tmp/aircode-venv
```

Install notes: [`docs/INSTALL.md`](docs/INSTALL.md) · Demo script: [`docs/DEMO.md`](docs/DEMO.md)  
Real Ollama is **founder/dev-tether only** — never `ollama pull` on customer air-gap images ([model packs](docs/operations/model-packs.md)).

---

## Architecture

```
Desk (Code - OSS + Continue, telemetry off) · Desk Web (:8091)
        │  LAN · Bearer token
        ▼
Gateway (FastAPI)  — chat · RAG+citations · agent apply · audit · readiness · probe
        ├── Ollama  or  AIRCODE_DEMO_MOCK=1
        └── LanceDB
Admin (:8090) → seats · packs · signed media verify · audit export
Host target: Ubuntu 24.04 · egress deny · PHONE_HOME=0
```

[`architecture.md`](docs/architecture.md) · [`threat-model.md`](docs/threat-model.md) · [`airgap-updates.md`](docs/airgap-updates.md)

---

## What’s in the box

| Path | Role |
|---|---|
| [`apps/gateway`](apps/gateway) | FastAPI: OpenAI-compatible chat, RAG, audit, Admin APIs |
| [`apps/desk`](apps/desk) / [`desk-web`](apps/desk-web) | IDE Continue config + offline browser Desk |
| [`apps/admin`](apps/admin) | Operator console (incl. signed pack/update verify) |
| [`scripts/`](scripts) | `demo.sh`, `poc-stack.sh`, verify-update / model-pack, bake, harden |
| [`docs/`](docs/INDEX.md) | Security, ops, GTM, research, status |
| [`models/packs`](models/packs/README.md) | Manifests only — **weights never in git** |

---

## Security posture (honest)

- Never-phone-home by design — [`docs/never-phone-home.md`](docs/never-phone-home.md)
- Private vuln reports — [`SECURITY.md`](SECURITY.md)
- Questionnaire / IR / data-handling pack — [`docs/security/`](docs/security/README.md)
- SBOM + gitleaks in CI · offline signature verify for updates & model packs
- **Deliberately deferred:** production cosign root ceremony, ISO Packer bake on metal, counsel-reviewed contracts — see [`PORTFOLIO-WRAP`](docs/status/PORTFOLIO-WRAP.md)

---

## License

Proprietary — all rights reserved ([`LICENSE`](LICENSE)). Model weights are not in this repo.  
Changelog: [`CHANGELOG.md`](CHANGELOG.md) · Maintainer: [@Manasvi-1](https://github.com/Manasvi-1)
