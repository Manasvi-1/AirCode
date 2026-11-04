# Security Policy — AirCode

## Reporting a vulnerability

**Do not** open a public GitHub issue for security reports.

Please report vulnerabilities privately via:

- **GitHub Security Advisories** on this repository (preferred if you have access), or  
- **Email:** `security@REPLACE-WITH-YOUR-DOMAIN`  

Include:

1. Short description and affected component (`desk` / `gateway` / `admin` / `image` / update path)  
2. Reproduction steps or PoC (non-destructive preferred)  
3. Impact assessment (exfil, auth bypass, unsigned update accept, etc.)  
4. Your contact and whether you want acknowledgment by name  

We aim to **acknowledge within 3 business days** and to provide a status update within 10 business days. Complex issues may take longer; we will say so.

## Supported versions

| Version | Support |
|---|---|
| Latest tagged release on `main` | Supported |
| Older tags | Best-effort until first enterprise support contracts |

Bootstrap phase: security fixes land on `main` and the latest `v0.x.y` tag.

## Product security commitments (design)

- **Never phone home** on customer images — see `docs/never-phone-home.md`.  
- **No customer source or prompts used for training** — no training pipeline in product; contractual language to match.  
- **Air-gap updates** via signed media (`cosign` + pinned root key); unsigned updates refused.  
- **Audit logs** for auth, admin actions, and request metadata (full prompt capture off by default).  

## Compliance language (important)

AirCode is **designed for air-gapped and regulated environments**.  

We do **not** claim SOC 2, ISO 27001, HIPAA, or similar certification unless an independent auditor has issued that attestation. Ask for our current questionnaire pack and control narrative instead.

## Safe harbor

We welcome good-faith research. Avoid:

- Accessing partner or customer data  
- Degrading availability of production design-partner units  
- Public disclosure before we confirm a fix or coordinated date  

## Prefer private coordination

If you are unsure whether something is a vulnerability, email anyway. Thank you for helping keep AirCode trustworthy.
