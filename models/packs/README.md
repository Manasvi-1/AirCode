# Model packs

**Weights are never stored in git.** This directory holds manifests + checksums guidance only.

| Audience | Action |
|---|---|
| Founder / `dev_tether` | `ollama pull` or `AIRCODE_DEV_TETHER=1 bash scripts/fetch-model-pack.sh` |
| Customer air-gap | Apply signed USB pack; `python3 scripts/verify-model-pack.py --pack-dir … --require-sig` |
| CI | Fake fixtures only — no network, no real weights |

Runbook: [`docs/operations/model-packs.md`](../../docs/operations/model-packs.md) · Updates: [`docs/airgap-updates.md`](../../docs/airgap-updates.md)

## Manifest schema

Each `*.manifest.json` should include:

| Field | Level | Purpose |
|---|---|---|
| `pack_id` | pack | Stable id (e.g. `qwen25-coder-14b-q5`) |
| `version` | pack | Pack revision date/semver |
| `audience` | pack | `customer_offline` or `dev_tether` |
| `models[].name` | model | Display / logical name |
| `models[].ollama_tag` | model | Tag for founder `ollama pull` |
| `models[].role` | model | e.g. `code_chat_completions`, `embeddings` |
| `models[].filename` | model | Relative name under USB `weights/` |
| `models[].format` / `quant` | model | e.g. `gguf` / `Q5_K_M` |
| `models[].license` | model | Human-readable license note |
| `models[].license_class` | model | `apache_style` \| `llama_style` \| `verify_upstream` |
| `models[].redistributable` | model | `yes` \| `no` \| `check_before_ship` |
| `models[].sha256` | model | 64-hex digest, or `REPLACE_AFTER_DOWNLOAD` until weighed |

After download on a founder box, replace every `REPLACE_AFTER_DOWNLOAD` with the real sha256 before signing a customer USB pack.

## Commands

```bash
# Lint repo manifests (placeholders OK)
python3 scripts/verify-model-pack.py
# or
make model-pack-verify

# Verify a built USB pack directory
python3 scripts/verify-model-pack.py --pack-dir /media/aircode-model-pack-… --require-sig
```
