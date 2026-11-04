# AirCode — Live Status Review

**Audience:** Manasvi (founder)  
**Stamp:** 2026-11-04 ~22:00 UTC · Asia/Calcutta ~03:30 next calendar day  
**Repo:** https://github.com/Manasvi-1/AirCode (private)  
**Store SoT:** `/cursor/stores/self/repos/AirCode/`  
**Product rule:** designed for air-gapped and regulated environments — **not** SOC 2 / HIPAA / ISO certified.

---

## 1. One-line verdict

**Software PoC is live on GitHub at v2.2.0** — GPU-free demo, tests, Admin, Desk Web, and Docker-free stack work end-to-end. Remaining blockers for a cage PoC are **metal (14B quality)**, **counsel/entity**, and **production cosign ceremony** — not “missing monorepo.”

---

## 2. Source of truth (inspected)

| Surface | State |
|---|---|
| GitHub `main` | `2a034961a30509f291c579a0a5b21d470ac77d26` — *release: AirCode v2.2.0 runnable PoC stack (#4)* |
| Tag `v2.2.0` | Annotated → same commit as `main` tip |
| Prior tags | `v2.1.1` → `5d094f0` · `v2.1.0` → `c11440d` · `v2.0.0` → `a8cb566` · `v1.1.0` · `v1.0.0` |
| Open PRs | **None** (all feature branches deleted after merge) |
| Merged PRs | [#1](https://github.com/Manasvi-1/AirCode/pull/1) polish · [#2](https://github.com/Manasvi-1/AirCode/pull/2) v2.1.x · [#3](https://github.com/Manasvi-1/AirCode/pull/3) research · [#4](https://github.com/Manasvi-1/AirCode/pull/4) v2.2.0 |
| CI on `main` | Latest push **success** (`lint-test`, `gitleaks`, `sbom`) |
| Store mirror | Matches `2a03496` / `VERSION=2.2.0` |
| Weights in git | **None** (manifests + verify tooling only) |

---

## 3. What is built (software)

### Product runtime
- **Gateway (FastAPI):** chat/completions, embeddings, RAG index/search/chat + citations, agent confirm-write, seats, audit, metrics, readiness, phone-home probe, deep health, network mode
- **Desk:** Continue config (telemetry off, LAN `apiBase`)
- **Desk Web:** offline-first browser Desk (system fonts; no required CDN) on `:8091`
- **Admin:** static console — status, readiness, probe, deep health, models, seats, audit export on `:8090`
- **PoC stack:** `scripts/poc-stack.sh` / `make poc-up` — Gateway+Admin+Desk **without Docker**
- **Demo:** `scripts/demo.sh` — readiness → 71 tests → harness → mock RAG+citations → probe → UI smoke → prints real Ollama path

### Trust / ops tooling
- Never-phone-home overlay + egress-deny dry-run + desk telemetry assertions in CI
- Offline **update** verify (HMAC bootstrap / cosign) + apply dry-run
- Offline **model-pack** verify (`verify-model-pack.py`) + founder-only fetch (`AIRCODE_DEV_TETHER=1`)
- Bake / harden / SBOM / release tarball scripts
- GTM + security questionnaire + research playbook under `docs/`

### Verified locally (v2.2.0)
| Check | Result |
|---|---|
| `make test` | **71** passed (60 gateway + 9 image + 2 evals) |
| `bash scripts/demo.sh` | **DEMO PASS** |
| Fresh `install-dev.sh` | OK |
| `make poc-up` | Gateway/Admin/Desk HTTP 200 |
| CI on merge | Green |

---

## 4. Gaps (honest)

### Blocked on metal / ceremony / counsel (do not fake)
| Gap | Why it matters | Owner path |
|---|---|---|
| Real 14B inference quality | Funder/partner “does it code?” | AC-Dev RTX 4060 Ti 16GB + Ollama packs |
| Production cosign root | Trust theater for cage IT | Offline ceremony / YubiKey; pin `/etc/aircode/root.pub` |
| Full ISO Packer bake | Unbox narrative | Founder build host + ISO |
| Entity + counsel LOI | Cannot send LOI as legal | Lawyer / CA after interest |
| Cage install | Design-partner proof | Travel + BOM after ≥2 air-gap discovery confirms |

### Software gaps still worth shipping (no metal required)
| Gap | Impact | Priority |
|---|---|---|
| **Admin “verify signed model pack / update from media”** | Playbook #1 — CISO trust theater; scripts exist, Admin/API not wired | **P0 next** |
| Ollama smoke that skips cleanly when no daemon | Founder GPU path clarity beyond docs | P1 |
| Admin model-pack **apply** (install into runtime) | Still env-specific; start with verify + audited dry-apply | P1 |
| Token hashing / rotate via Admin | Plan hardening checklist | P2 |
| Measured Secure Boot / LUKS status in Admin | Needs metal facts | P2 (metal) |
| Dependabot noise on `main` | Queue noise only | Ignore / batch |

---

## 5. What “done” looks like for the next 14 founder days

Software-only (this Project can advance):
1. Admin + Gateway: verify signed update + model pack from allowlisted media paths; show sig status; audit events.
2. `scripts/ollama-smoke.sh`: real path when Ollama up; explicit SKIP when not (CI stays green).
3. Keep demo/poc-stack green; no weights in git; no certification claims.

Founder-owned (outside agent):
1. Fill ICP CSV warms (≥5); book discovery (script already in-repo).
2. Hardware inventory / Day-11 buy gate per playbook.
3. Record unlisted demo video when GPU path exists.

---

## 6. Decision for immediate next slice

**Start P0:** wire **signed offline model-pack + update verify into Gateway Admin API + Admin UI** (reuse `verify-model-pack.py` / `verify-update.py`; refuse unsigned; GPU-free fixture tests). Optionally add Ollama smoke script with skip-if-missing.

Not starting: Packer ISO, cosign ceremony, LOI counsel, GPU purchase.

---

## 7. Quick commands (current main)

```bash
git clone https://github.com/Manasvi-1/AirCode.git && cd AirCode
bash scripts/install-dev.sh
bash scripts/demo.sh          # DEMO PASS
make poc-up                   # :8080 :8090 :8091 — Ctrl+C stops
```

Real Ollama (founder host only):

```bash
AIRCODE_DEV_TETHER=1 bash scripts/fetch-model-pack.sh
AIRCODE_DEMO_MOCK=0 AIRCODE_OLLAMA_BASE=http://127.0.0.1:11434 bash scripts/poc-stack.sh
```

---

*Living document — update SHA/tag rows when `main` moves. Mirror: `docs/status/LIVE-STATUS.md` in-repo.*

---

---

## Shipped update (v2.2.1)

- [PR #5](https://github.com/Manasvi-1/AirCode/pull/5) LIVE-STATUS → `227aae9`
- [PR #6](https://github.com/Manasvi-1/AirCode/pull/6) Admin offline media verify → **`main` / tag `v2.2.1` @ `6186280177d4da2d77737cb54d466694ba00c242`**
- Tests: **76** (65 gateway + 9 image + 2 evals)
- `make ollama-smoke` SKIP-clean without daemon


