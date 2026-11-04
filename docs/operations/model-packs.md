# Model packs — offline delivery runbook

**Weights never live in git.** Manifests under `models/packs/` describe what an appliance may load; actual GGUF/safetensors arrive via founder tether or signed USB media.

Sacred rule: **customer air-gap images must not curl public model hosts** (`huggingface.co`, `ollama.com`, `registry.ollama.ai`, etc.). Founder/dev tether machines may pull.

Full never-phone-home story: [`docs/never-phone-home.md`](../never-phone-home.md). Signed OS/app updates: [`docs/airgap-updates.md`](../airgap-updates.md).

---

## Paths at a glance

| Audience | How models arrive | Network |
|---|---|---|
| Founder / `dev_tether` | `ollama pull` (recommended) or `scripts/fetch-model-pack.sh` | Allowed on tethered build box only |
| Customer air-gap | Apply pack from USB/optical media | **None** for weights — verify + install local files only |
| CI / unit tests | Tiny fake fixtures | None |

---

## 1. Founder / dev tether (recommended)

On a **networked founder box** (never on a customer cage image):

```bash
# Code model (14B class — needs GPU RAM; Q5 is a practical default)
ollama pull qwen2.5-coder:14b

# Embeddings for RAG
ollama pull nomic-embed-text

# Point gateway at local Ollama
AIRCODE_DEMO_MOCK=0 AIRCODE_OLLAMA_BASE=http://127.0.0.1:11434 \
  bash scripts/run-gateway.sh
```

Optional helper (same policy — **refuses** unless `AIRCODE_DEV_TETHER=1`):

```bash
AIRCODE_DEV_TETHER=1 bash scripts/fetch-model-pack.sh
# or a specific pack id:
AIRCODE_DEV_TETHER=1 bash scripts/fetch-model-pack.sh qwen25-coder-14b
```

`fetch-model-pack.sh` only wraps `ollama pull` for tags listed in the pack manifest. It does **not** scrape Hugging Face and must **not** be shipped as a customer entrypoint.

### Recommended tags (bootstrap)

| Role | Ollama tag | Notes |
|---|---|---|
| Code chat / completions | `qwen2.5-coder:14b` | Primary PoC coding model |
| Embeddings | `nomic-embed-text` | RAG indexer / `/v1/embeddings` |

Smaller founder laptops can substitute `qwen2.5-coder:7b` for smoke; keep the 14B pack as the appliance target unless BOM says otherwise.

---

## 2. Offline USB pack layout

Ship a directory (or tarball of it) on customer-approved media:

```text
aircode-model-pack-<pack_id>-<version>/
├── manifest.json          # same schema as models/packs/*.manifest.json
├── checksums.sha256       # sha256sum of every file under weights/ (+ optional extras)
├── pack.sig               # HMAC (CI/founder) or cosign signature over checksums.sha256
├── LICENSE-NOTES.txt      # upstream license excerpts + redistribution decision
└── weights/
    ├── qwen2.5-coder-14b-q5_k_m.gguf
    └── nomic-embed-text.gguf
```

Manifest fields (see `models/packs/README.md`):

- `pack_id`, `version`, `audience` (`customer_offline` | `dev_tether`)
- Per model: `name`, `role`, `ollama_tag`, `filename`, `format`, `quant`, `license`, `license_class`, `sha256`, `redistributable`

After download on the founder box, **replace** every `REPLACE_AFTER_DOWNLOAD` sha256 with the real digest before signing the pack.

### Build checksums + sign (founder)

```bash
cd /media/aircode-model-pack-…/
find weights -type f -print0 | sort -z | xargs -0 sha256sum > checksums.sha256
# Also record digests inside manifest.json models[].sha256

# HMAC bootstrap (CI / dry-run) — production prefers cosign
echo 'offline-root-key' > /tmp/model-pack.hmac   # use real offline key in prod
python3 /path/to/AirCode/scripts/verify-model-pack.py \
  --pack-dir . --key /tmp/model-pack.hmac --sign
```

Cosign (when available): sign `checksums.sha256` the same way as update bundles (`scripts/sign-release.sh` pattern).

---

## 3. Customer air-gap — apply from media only

On the appliance (egress deny / `PHONE_HOME=0`):

```bash
# Mount USB, then:
python3 /opt/aircode/scripts/verify-model-pack.py \
  --pack-dir /media/aircode-model-pack-… \
  --key /etc/aircode/root.pub \
  --require-sig

# On success only — copy weights into the local Ollama/models volume
# (exact install path is image-specific; never curl a registry)
```

Verify behavior:

- Refuses missing weight files
- Refuses sha256 mismatch vs manifest / `checksums.sha256`
- With `--require-sig`, refuses missing/bad `pack.sig`
- **Performs no network I/O**

Do **not** run `fetch-model-pack.sh` or `ollama pull` on customer air-gap images.

---

## 4. License caution (open-weight ≠ always redistributable)

Before shipping a commercial appliance USB that **includes** weights:

| Class | Examples | Check before ship |
|---|---|---|
| Apache-style / permissive open-weight | Many Qwen2.5 releases (verify **current** Qwen license text) | Confirm Apache-2.0 (or equivalent) still applies to the exact artifact; keep attribution; ship `LICENSE-NOTES.txt` |
| Llama-style / community / custom | Llama, some CodeLlama variants | Often **non-commercial or restricted redistribution**; may forbid including weights in a paid appliance image without Meta (or upstream) terms compliance |
| Embeddings | `nomic-embed-text` | Verify Nomic / upstream license for redistribution in a commercial product |

**Always:**

1. Read the upstream license for the **exact** tag/quant you ship — licenses change.
2. Record go/no-go in the pack’s `LICENSE-NOTES.txt` and `models[].redistributable`.
3. When in doubt: customer pulls on their tethered staging host under their own license acceptance, then air-gaps the verified pack — AirCode still never phones home from the cage.
4. AirCode’s repo `LICENSE` is proprietary for the software; model licenses are separate (see root `LICENSE`).

This runbook is **not** legal advice. Counsel before commercial redistribution of any weight files.

---

## 5. Developer commands

```bash
# Schema + fixture verify (no real weights)
make model-pack-verify VENV=/tmp/aircode-venv

# Explicit pack dir (USB mount or fixture)
python3 scripts/verify-model-pack.py --pack-dir /path/to/pack

# Manifest-only lint (repo manifests may use REPLACE_AFTER_DOWNLOAD placeholders)
python3 scripts/verify-model-pack.py --manifest models/packs/qwen25-coder-14b.manifest.json --allow-placeholders
```

CI runs the GPU-free fixture tests; it does **not** download models.

## Admin verify (v2.2.1+)

Gateway: `POST /admin/model-packs/verify` — paths under `AIRCODE_MEDIA_ALLOW_ROOTS` (defaults to index allow roots). Refuses unsigned packs. `dry_apply: true` records audit only; does **not** copy weights onto the host.

