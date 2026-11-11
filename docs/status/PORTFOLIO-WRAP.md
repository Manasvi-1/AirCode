# AirCode — Portfolio wrap (v2.3.0)

**Stamp:** 2026-11-11  
**Audience:** Founder / portfolio reviewers  
**Tone:** Complete software PoC — honest pre-production, not a fake product launch.

---

## One-line

AirCode is a **finished medium-scope software appliance PoC**: offline Gateway + Desk/Admin, RAG with citations, never-phone-home CI, and signed offline media verify — runnable GPU-free via `demo.sh`. Hardware quality, legal entity, and production key ceremony are **out of scope for this repo milestone**.

---

## What shipped (software)

| Area | Delivered |
|---|---|
| Gateway | Chat/embeddings, RAG index/chat + citations, agent confirm-write, seats, audit, readiness, phone-home probe |
| UX | Continue Desk config (telemetry off), Desk Web, Admin console + offline media verify UI |
| Trust tooling | Update/model-pack verify scripts + Admin APIs; egress/phone-home checks in CI |
| Ops | `install-dev`, `demo.sh`, `poc-stack.sh`, bake/harden/SBOM/release helpers |
| Docs | Threat model, never-phone-home, security questionnaire, GTM pack, research playbook, LIVE-STATUS |
| Quality | CI: lint-test · gitleaks · sbom · GPU-free unit/eval suite |

**Prove locally:** `bash scripts/install-dev.sh && bash scripts/demo.sh`

---

## Deliberately deferred (not unfinished stubs)

| Item | Why deferred |
|---|---|
| Real 14B inference on partner metal | Needs GPU SKU + Ollama packs — founder hardware path |
| Production cosign root / YubiKey ceremony | Offline ceremony; HMAC bootstrap covers CI/PoC |
| Full Ubuntu ISO Packer bake | Founder build host |
| Entity, MSA, counsel-reviewed LOI | Licensed counsel |
| SOC 2 / HIPAA / ISO claims | Never claim without attestation |
| Weights in git | Policy — manifests only |

---

## GitHub About (paste into repo Description)

```
Air-gapped coding & docs AI appliance PoC — local Gateway, RAG, Admin, never-phone-home CI. Pre-production software; no cloud egress by design.
```

**Optional topics:** `air-gap`, `offline-llm`, `fastapi`, `rag`, `enterprise`, `never-phone-home`, `poc`, `ollama`, `security`

**Website (optional):** leave blank or link internal docs when public.

---

## Tags

- Software line: `v2.3.0` (`VERSION`)
- Portfolio marker: `v2.3.0-portfolio` (annotated, same tip)

---

*This wrap closes the “half-built repo” look. Next real work is metal + discovery, not more monorepo scaffolding.*
