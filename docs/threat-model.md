# AirCode Threat Model v0

**Status:** Bootstrap draft (Day 7)  
**Product:** AirCode appliance + AirCode Desk + AirCode Admin  
**Scope:** Single-box PoC / design-partner unit on Ubuntu 24.04 + NVIDIA + Ollama  
**Non-scope:** Multi-site fleet SaaS, custom silicon, cloud control plane  
**Related:** `never-phone-home.md`, venture plan §6

---

## 1. System overview

```
Developer laptop (AirCode Desk: Code - OSS + Continue)
        │  LAN only (optional mTLS / API token)
        ▼
AirCode appliance
  Gateway (auth, rate limit, audit) → Ollama (LLM + embed)
                                   → LanceDB (RAG)
  Admin UI (seats, models, updates, network mode)
  Host: Ubuntu 24.04 · LUKS · UFW default-deny · no cloud services
```

**Trust boundary:** Physical appliance under customer control; inference and indexes never leave the box in **Air-gap** mode.

---

## 2. Assets

| Asset | Sensitivity | Notes |
|---|---|---|
| Customer source code / docs in RAG | Critical | Primary reason buyers exist |
| Prompts & completions | High | May contain secrets/IP |
| Model weights / model packs | Medium | License + integrity |
| Audit logs | High | Forensics; avoid storing full prompts by default |
| Signing keys (AirCode root) | Critical | Offline / hardware-backed |
| Seat credentials / API tokens | High | Hashed at rest; rotatable |
| Admin configuration / network mode | High | Misconfig → egress |

---

## 3. Actors

| Actor | Intent |
|---|---|
| Developer with seat | Productive coding; may err (paste secrets into chat) |
| Malicious insider with seat | Exfil via agent tools / USB / screenshot |
| Appliance admin | Legitimate ops; high privilege |
| Network attacker on LAN | Probe API, replay tokens |
| Supply-chain attacker | Poison dependency, model, or update bundle |
| Thief with stolen disk | Cold access to NVMe |
| Founder / vendor | Must not receive customer code or telemetry |

---

## 4. Threats & mitigations (v1)

| ID | Threat | Mitigation (bootstrap → harden) |
|---|---|---|
| T1 | Prompt/code exfil to internet | Air-gap default; no default route; UFW/nftables deny egress; CI/image assert `PHONE_HOME=0` |
| T2 | Compromised update accepted | `cosign` signatures; pinned root key; refuse unsigned; retain N-1 generation |
| T3 | Stolen disk read | LUKS full-disk encryption; TPM unlock when available |
| T4 | Malicious seat abuse | Local RBAC; audit JSONL; disable terminal tools by policy; repo allowlists |
| T5 | Poisoned model/deps | Checksums in model pack manifests; SBOM (Syft); pin hashes |
| T6 | Lateral movement from Desk | API tokens; bind services to LAN; guidance for mgmt VLAN; no SSH from Desk by default |
| T7 | Founder laptop compromise → signing key theft | Keys offline / YubiKey; never in GitHub Actions if avoidable |
| T8 | Accidental telemetry in OSS components | Disable Continue anonymous telemetry; strip cloud endpoints in image bake; phone-home tests |
| T9 | Prompt retention liability | Default audit = metadata only; full-prompt capture opt-in + retention limit |
| T10 | Bad agent writes / destructive terminal | Confirm-before-write; allowlists; admin kill switch for tools |

---

## 5. Network modes

| Mode | Risk note |
|---|---|
| **Air-gap (default)** | Lowest egress risk; updates via USB/offline media only |
| **Allowlisted sync** | Customer-defined proxy for **signed update manifests only** — never prompts/code |
| **Dev tether** | Founder build units only — **must not** ship in customer image |

---

## 6. Out of scope for v0 analysis

- Nation-state with prolonged physical access + TPM break  
- Side-channel against GPU inference  
- Formal verification of LLM output safety  
- Compliance certification mapping (SOC 2 / HIPAA) — readiness practices only  

---

## 7. Assumptions

1. Customer places the appliance on a controlled LAN segment.  
2. Developers do not mount arbitrary untrusted USB into production units without policy.  
3. Local models will hallucinate; product liability limited by AUP + human-in-loop defaults.  
4. No PHI in v1 demos unless counsel and program say otherwise.

---

## 8. Open questions (resolve by Day 30)

- [ ] Token storage format (hash algorithm, rotation UX)  
- [ ] Whether Admin TLS is self-signed local CA or customer-provided certs  
- [ ] Full-prompt audit: default retention days if enabled  
- [ ] Measured boot story honesty statement for Secure Boot limitations  

---

## 9. Change log

| Date | Author | Change |
|---|---|---|
| 2026-11-04 | Founder | v0 bootstrap threat model |

*Update this document whenever a feature touches network, export, update, or auth.*
