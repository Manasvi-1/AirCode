# AirCode v2.0 — Complete software PoC release

**Date:** 2026-11-05 (Asia/Calcutta)  
**Decider:** Manasvi (max-ability finish; no questions)

## Version choice

**v2.0.0** = coherent “first PoC customer + funder demo” software release.  
Includes all prior gateway/appliance kit work **plus** go-to-market pack, security questionnaire pack, operations runbooks, release tarball builder, and automated readiness gate.

## In scope (delivered as software in store)

Everything from v1.0–v1.1, plus:

- GTM: pitch, LOI outline, discovery script, ICP CSV, demo video script, funder checklist  
- Security: expanded questionnaire, data handling, incident response outline, air-gap proof template  
- Ops: PoC install runbook, support boundaries, release packaging script  
- Product: `/admin/readiness`, release smoke eval, docs index  

## Explicit leftovers (cannot fake in this environment)

| Leftover | Needs |
|---|---|
| ~~Push to `Manasvi-1/AirCode`~~ | **Done** — `main` + `v2.0.0` @ `a8cb566` |
| Real 14B inference quality on partner metal | GPU workstation + Ollama model pull |
| Full Ubuntu ISO Packer bake | Founder build host + ISO |
| Production cosign root key | Offline ceremony / YubiKey |
| Entity, MSA, counsel-reviewed LOI | Licensed lawyer / CA |
| SOC 2 / HIPAA / ISO claims | Auditor — never claim until true |
| Paid design-partner cage install | Travel + hardware BOM |

## Software leftovers advanced without metal/lawyer

- Expanded ICP CSV (30 EXAMPLE rows) + `icp-fill-guide.md`
- `founder-hardware-path-14-day.md` — next execution window post-push
- Repo professionalism pass (README, policies, `.github`, docs INDEX, CI gitleaks CLI)
- **v2.1.0** model-pack offline delivery: runbook + `verify-model-pack.py` + founder-only fetch (still no weights in git; real 14B quality remains metal-gated)
- **v2.1.1** desk-web + gateway phone-home probe / RAG citations / `/health/deep` (offline-safe browser Desk)
- **v2.2.0** runnable PoC stack: `poc-stack.sh`, expanded `demo.sh`, token/CORS alignment, Admin probe/deep-health — still no weights in git
- **v2.2.1** Admin offline media verify (`/admin/model-packs/verify`, `/admin/updates/verify`) + `ollama-smoke.sh` SKIP-if-missing
- **v2.3.0** portfolio wrap — README + `PORTFOLIO-WRAP.md`; no new runtime features

## Marketing rule (unchanged)

Say “designed for air-gapped and regulated environments.” Never claim certifications you do not have.
