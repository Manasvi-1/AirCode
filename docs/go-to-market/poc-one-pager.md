# AirCode — Proof of Concept (One-Pager)

**Tagline:** Air-gapped coding & docs AI that never phones home.  
**Audience:** Eng lead + CISO / InfoSec  
**Status:** v2.0 software PoC offer — not a certification claim  
**Canonical copy:** also at [`../poc-one-pager.md`](../poc-one-pager.md)  

---

## Problem

Teams are slower without coding AI — but cloud agents are blocked because **source and prompts cannot leave the boundary**. DIY Ollama under desks is fragile and un-auditable.

## Solution

**AirCode** packages local models + Desk (Code - OSS + Continue) + Gateway (audit, RAG, never-phone-home) + Admin. Default mode is **air-gap**.

## What you get in a 2-week PoC

| Item | Detail |
|---|---|
| Software | AirCode stack: Gateway, Desk config, Admin, audit JSONL, RAG, signed update verify |
| Runtime | Ollama on agreed GPU host (or founder AC-PoC unit) |
| Model pack | Open code model + embeddings — checksums in `models/packs/` (weights offline) |
| Scope repos | Internal tools + docs first |
| Success review | Joint readout with Eng + Security |

## Success criteria (edit jointly)

1. Completions + codebase chat with **no default route** (air-gap proof).  
2. Engineers complete real tickets using Desk.  
3. Security questionnaire review — no critical open findings, or dated remediations.  
4. Audit log export for sample session metadata.  
5. `PHONE_HOME=0` verified.

## What we never do

- Send prompts/code/telemetry to AirCode servers  
- Claim SOC 2 / HIPAA / ISO certification  
- Train on your code  
- Require internet for inference  

## Contact

**Manasvi Gowda P** · AirCode · Email: `REPLACE`

*[COUNSEL] Review before letterhead. Not legal advice.*
