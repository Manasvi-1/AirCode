# AirCode — Model tier matrix (code + embed)

**Stamp:** 2026-11-05 Asia/Calcutta · companion to [`../aircode-low-cost-strength-playbook.md`](../aircode-low-cost-strength-playbook.md)  
**Runtime default:** Ollama on Ubuntu appliance · GGUF via llama.cpp path OK  
**Rule:** Customer images never pull from the public internet. Licenses below are **signals to re-verify** — not counsel approval.

---

## Code models by VRAM

| VRAM tier | Primary pick | Ollama tag (typical) | Quant | Approx VRAM feel | License signal | Redistribute in USB pack? | Notes |
|---|---|---|---|---|---|---|---|
| **8GB** | Qwen2.5-Coder 7B | `qwen2.5-coder:7b` | Q4_K_M default | ~5–7GB | Apache-2.0 | Likely with attribution — verify | Smoke / Lite only; agent quality limited |
| **8GB fallback** | Qwen2.5-Coder 3B | `qwen2.5-coder:3b` | Q4 | ~2GB | **Research / restricted on some checkpoints** | Prefer **avoid** commercial pack | Check exact HF license — 3B called out as non-Apache in aggregators |
| **12GB** | Qwen2.5-Coder 14B | `qwen2.5-coder:14b` | **Q4_K_M** | ~12GB tight | Apache-2.0 | Likely — verify | Short context; leave headroom for embed+KV |
| **16GB (SKU)** | Qwen2.5-Coder 14B | `qwen2.5-coder:14b` + Q5 artifact | **Q5_K_M** preferred | Comfortable vs Q4 | Apache-2.0 | Likely — verify | **Bootstrap default** / AC-PoC honesty bar |
| **16GB stretch** | Qwen3-Coder 30B-A3B MoE | `qwen3-coder:30b` | Q4_K_M | ~19GB file — may need offload/24GB | Apache-2.0 (Ollama blob) | Likely — verify | Eval monthly; may not fit cleanly on 16GB |
| **24GB** | Qwen2.5-Coder 32B | `qwen2.5-coder:32b` | Q4_K_M | ~20–23GB tight | Apache-2.0 | Likely — verify | AC-Pro dense path |
| **24GB alt** | Qwen3-Coder 30B-A3B | `qwen3-coder:30b` | Q4_K_M | ~19GB + KV | Apache-2.0 | Likely — verify | Often better latency than dense 32B |
| **Avoid commercial** | Codestral 22B | (various) | Q4 | ~13–14GB | MNPL / non-production | **No** | Non-production license class |
| **Counsel / customer-supplied** | DeepSeek-Coder-V2 | `deepseek-coder-v2:*` | Q4 | tag-dependent | Custom + use restrictions | Prefer customer-supplied | Pass restrictions to users if used |
| **Counsel / customer-supplied** | Llama / CodeLlama family | varies | varies | varies | Meta community-style | Usually **not** in paid appliance image | BYOW (bring your own weights) |

**AirCode manifest today:** `qwen25-coder-14b` pack → `qwen2.5-coder:14b` + `nomic-embed-text` (`models/packs/qwen25-coder-14b.manifest.json`).

---

## Embedding models

| Model | Ollama tag | Footprint | License signal | When |
|---|---|---|---|---|
| **nomic-embed-text** | `nomic-embed-text` | Small (CPU OK) | Apache-2.0 | **Default** English-heavy repos/docs |
| **BGE-M3** | `bge-m3` (if published) / GGUF | Heavier | MIT | Multilingual corpora |
| mxbai-embed-large | varies | Medium | Apache-2.0 (verify) | Optional English precision; 512-token limit caveat |

**Switching embedders re-indexes everything** — pick once per PoC.

---

## Quant cheat-sheet

| Quant | 14B VRAM ballpark | Quality for coding agents | Recommendation |
|---|---|---|---|
| Q3 / heavy IQ | Fits 8–10GB | Weak edits / hallucinations risk | Demo-only desperation |
| Q4_K_M | ~12GB coder | Good | 12GB cards; 32B-on-24GB |
| Q5_K_M | ~14–16GB | Better | **16GB SKU default** |
| Q8_0 | ~19GB | Marginal gain | 24GB experiments |
| FP16 | ~30GB+ | Reference | Eval harness only |

Figures vary with context length, concurrent requests, and embed cores — **measure on the unit**.

---

## Load paths (no phone-home)

| Step | Founder tether | Customer air-gap |
|---|---|---|
| Obtain | `ollama pull` / fetch script with `AIRCODE_DEV_TETHER=1` | Receive signed USB only |
| Verify | sha256 into manifest | `verify-model-pack.py --require-sig` |
| Install | Local Ollama / models volume | Copy weights after verify — **no registry** |
| Record | `LICENSE-NOTES.txt` + redistributable flag | Same files on media |

---

## Monthly re-check list

1. Do Ollama tags still match manifests?  
2. Did Qwen / Nomic publish license text changes?  
3. Any Apache MoE (Qwen3-Coder / Devstral-class) that beats 14B Q5 on `evals/coding-tasks`?  
4. Still refusing Codestral / unclear Llama USB redistribution?  

---

*Not legal advice. Counsel before commercial redistribution of any weights.*
