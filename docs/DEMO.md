# AirCode v1.0 — Demo Script (~10–12 min)

**Mode:** Funder / design-partner software demo  
**Default:** GPU-free mock (`AIRCODE_DEMO_MOCK=1`). Swap to real Ollama when hardware is ready.

## One command

```bash
cd /cursor/stores/self/repos/AirCode   # or your clone
bash scripts/demo.sh
```

## Manual beat sheet

1. **Promise:** Air-gapped coding & docs AI that never phones home.
2. **Health:** `curl http://127.0.0.1:8080/health` → `phone_home: 0`, `network_mode: airgap`.
3. **Index:** Fixture repo `fixtures/sample-repo` via `/v1/rag/index-path`.
4. **Ask codebase:** `/v1/rag/chat` — “How does authenticate work? What is the training policy?”
5. **Agent write (optional):** `/v1/agent/apply` with `confirm:false` fails; `confirm:true` writes under allowlist.
6. **Admin:** phone-home ok, metrics, audit export (metadata, not full prompts).
7. **Air-gap proof (hardware demo):** unplug NIC / no default route; repeat steps 2–4 against real Ollama.

## Real model (optional)

```bash
# On GPU host with Ollama + qwen2.5-coder + nomic-embed-text pulled:
AIRCODE_DEMO_MOCK=0 bash scripts/run-gateway.sh
```

Point Desk Continue `apiBase` at `http://127.0.0.1:8080/v1` (see `apps/desk/continue/config.json`).

## What not to claim

Do not say SOC 2 / HIPAA / ISO certified. Say “designed for air-gapped and regulated environments.”
