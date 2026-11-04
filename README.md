# AirCode

**Air-gapped coding & docs AI that never phones home.**

AirCode is a plug-and-code appliance stack: local LLM runtime (Ollama), FastAPI gateway with audit logging, LanceDB RAG, and AirCode Desk (Code - OSS + Continue) pointed only at the appliance.

> Customer images ship with `PHONE_HOME=0`. See [`docs/never-phone-home.md`](docs/never-phone-home.md).

## Monorepo layout

| Path | Role |
|---|---|
| `apps/gateway` | FastAPI OpenAI-compatible proxy → Ollama, audit JSONL, RAG |
| `apps/desk` | Continue / Desk configs (telemetry off, local API only) |
| `apps/admin` | Admin UI stub (seats, models, logs export) |
| `packages/policy` | Network modes, AUP |
| `packages/sbom` | SBOM helpers |
| `image/` | Bake stubs + phone-home regression tests |
| `models/packs` | Manifests + checksums (**weights never in git**) |
| `docs/` | Architecture, threat model, air-gap updates |
| `scripts/` | Sign / verify / apply offline updates; egress-deny; index-repo |
| `evals/` | Air-gap demo harness + coding-task stubs |

## Quick start (dev, GPU-free)

```bash
# From repo root (venv outside Project store if symlinks fail)
make install VENV=/tmp/aircode-venv
make test VENV=/tmp/aircode-venv

# Run gateway against a mock/local Ollama (optional)
export AIRCODE_OLLAMA_BASE=http://127.0.0.1:11434
export AIRCODE_API_TOKEN=dev-token
export AIRCODE_AUDIT_PATH=/tmp/aircode-audit.jsonl
export AIRCODE_PHONE_HOME=0
uvicorn aircode_gateway.main:app --app-dir apps/gateway --host 127.0.0.1 --port 8080
```

Or with Compose (gateway + optional Ollama):

```bash
make up
# Gateway: http://127.0.0.1:8080/health
```

## Desk

Copy `apps/desk/continue/config.json` into your Continue config dir and set `apiBase` to the appliance gateway (`http://<appliance>:8080/v1`). Telemetry is disabled.

## Security

- Report vulnerabilities per [`SECURITY.md`](SECURITY.md) — not public issues.
- Threat model: [`docs/threat-model.md`](docs/threat-model.md).
- Never phone home: [`docs/never-phone-home.md`](docs/never-phone-home.md).

## License

Proprietary for appliance/gateway/admin/image (see `LICENSE`). Config examples under `apps/desk` may be reused under MIT terms noted in that folder.
