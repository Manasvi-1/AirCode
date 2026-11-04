# AirCode

**Air-gapped coding & docs AI that never phones home.**  
**Version:** 2.0.0 — complete software PoC + funder pack

> `PHONE_HOME=0` on customer images. See [`docs/never-phone-home.md`](docs/never-phone-home.md).  
> Scope: [`docs/DECISIONS-v2.md`](docs/DECISIONS-v2.md) · Docs index: [`docs/INDEX.md`](docs/INDEX.md)

## One-command demo (no GPU)

```bash
bash scripts/install-dev.sh
bash scripts/demo.sh
python3 scripts/check-readiness.py
```

## Full kit

```bash
make test VENV=/tmp/aircode-venv
make bake && make sbom && make harden
bash scripts/make-release.sh   # offline software tarball
```

## Layout

| Path | Role |
|---|---|
| `apps/gateway` | FastAPI gateway: chat, RAG, audit, agent apply, readiness |
| `apps/desk` | Continue config (telemetry off) |
| `apps/admin` | Operator console |
| `docs/go-to-market` | Pitch, LOI, discovery, video script, funder checklist |
| `docs/security` | Questionnaire v2, IR, data handling, air-gap proof |
| `docs/operations` | PoC runbook, support boundaries |
| `scripts/` | Demo, bake, harden, release, verify-update, egress |
| `fixtures/sample-repo` | Demo codebase |

## Tests

```bash
make test VENV=/tmp/aircode-venv
make ci-local VENV=/tmp/aircode-venv
```

## Security

[`SECURITY.md`](SECURITY.md) · [`docs/threat-model.md`](docs/threat-model.md)
