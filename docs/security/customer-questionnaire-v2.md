# AirCode — Customer security questionnaire pack (v2)

**Status:** Bootstrap answers for design partners (CAIQ-lite oriented).  
**Not** a certification. Point reviewers at `threat-model.md` and `never-phone-home.md`.

## A. Architecture & data flow

| # | Question | Answer |
|---|---|---|
| A1 | Where does inference run? | On customer-controlled appliance / GPU host. No AirCode cloud control plane. |
| A2 | Do prompts/code leave the customer network? | Not in **airgap** mode. LAN to appliance only. |
| A3 | Subprocessors? | None for inference. OSS components run locally (Ollama, etc.). |
| A4 | Multi-tenant SaaS? | No. |

## B. Network & egress

| # | Question | Answer |
|---|---|---|
| B1 | Default network mode? | `airgap` — no default route; updates via signed offline media. |
| B2 | Phone-home / telemetry? | Forbidden on customer images (`PHONE_HOME=0`). CI + overlay tests. |
| B3 | Optional egress? | `allowlisted_sync` for **signed update manifests only** — never prompts/code. |
| B4 | Firewall? | nftables/UFW scripts; default deny; gateway/admin ports only. |

## C. Cryptography & updates

| # | Question | Answer |
|---|---|---|
| C1 | Encryption at rest? | LUKS on customer units (ops requirement; bake deferred to hardware). |
| C2 | Encryption in transit? | Optional LAN TLS (`scripts/gen-dev-certs.sh`); mTLS later. |
| C3 | Update integrity? | Verify signatures before apply; unsigned refused. |
| C4 | Model weights in git? | Never — manifests + checksums only. |

## D. Identity & access

| # | Question | Answer |
|---|---|---|
| D1 | Authn (v2 software)? | Local API bearer tokens + seat registry. |
| D2 | RBAC? | Seat roles (developer/admin) stub; harden with partner IdP later (OIDC). |
| D3 | Terminal/agent tools? | Admin kill switch; confirm-before-write for file apply. |

## E. Logging & retention

| # | Question | Answer |
|---|---|---|
| E1 | What is audited by default? | Request metadata (action, model, status, sizes) — **not** full prompts. |
| E2 | Full prompt capture? | Opt-in via `AIRCODE_AUDIT_FULL_PROMPTS`; retention customer-owned. |
| E3 | Export? | `GET /admin/audit/export`. |

## F. Training & IP

| # | Question | Answer |
|---|---|---|
| F1 | Train on customer code? | **No.** No training pipeline in product. |
| F2 | Vendor access to source? | Support never requires raw source dumps to founder cloud. |

## G. Compliance language

Designed for air-gapped and regulated environments. Practices align with common control families.  
**Not** SOC 2 / ISO 27001 / HIPAA certified unless an auditor attests.
