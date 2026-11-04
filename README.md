# AirCode

**Air-gapped coding & docs AI that never phones home.**  
**Version:** 1.1.0 (full software appliance kit · demo + bake/harden scripts)

> Customer images ship with `PHONE_HOME=0`. See [`docs/never-phone-home.md`](docs/never-phone-home.md).  
> Scope decisions: [`docs/DECISIONS-v1.md`](docs/DECISIONS-v1.md).

## Quick demo (no GPU)

```bash
bash scripts/install-dev.sh
bash scripts/demo.sh
# full kit extras:
make bake && make sbom && make harden
```

Manual guide: [`docs/DEMO.md`](docs/DEMO.md) · Install: [`docs/INSTALL.md`](docs/INSTALL.md) · Decisions: [`docs/DECISIONS-v1.1.md`](docs/DECISIONS-v1.1.md)

## Layout

| Path | Role |
|---|---|
| `apps/gateway` | FastAPI OpenAI-compatible proxy, RAG, audit, agent apply |
| `apps/desk` | Continue configs (telemetry off) |
| `apps/admin` | Operator console (static) |
| `fixtures/sample-repo` | Demo codebase for RAG |
| `packages/policy` | Network modes, AUP |
| `image/` | Overlay + phone-home / egress tests (bake deferred) |
| `models/packs` | Manifests only — **weights never in git** |
| `scripts/` | Demo, install, index, verify/apply update, egress-deny |
| `evals/` | Air-gap demo harness |

## Tests

```bash
make test VENV=/tmp/aircode-venv
# or: make ci-local VENV=/tmp/aircode-venv
```

## Security

Report via [`SECURITY.md`](SECURITY.md). Threat model: [`docs/threat-model.md`](docs/threat-model.md).

## License

Proprietary for gateway/admin/image (see `LICENSE`). Desk config examples may carry MIT notes.
