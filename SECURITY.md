# Security Policy — AirCode

## Reporting a vulnerability

**Do not** open a public GitHub issue for security reports.

Report privately via:

1. **GitHub Security Advisories** on this repository (preferred if you have access), or
2. **Email:** `security@REPLACE-WITH-YOUR-DOMAIN` (set before external design partners)

Include:

1. Short description and affected component (`desk` / `gateway` / `admin` / `image` / update path)
2. Reproduction steps or PoC (non-destructive preferred)
3. Impact assessment (exfil, auth bypass, unsigned update accept, etc.)
4. Your contact and whether you want acknowledgment by name

We aim to **acknowledge within 3 business days** and provide a status update within **10 business days**. Complex issues may take longer; we will say so.

Process-only questions (no exploit detail) may use the Security issue form under `.github/ISSUE_TEMPLATE/`.

## Supported versions

| Version | Support |
|---|---|
| `v2.0.x` (latest tagged on `main`) | Supported |
| `v1.x` | Best-effort during bootstrap |
| Older / untagged | Unsupported |

Security fixes land on `main` and ship in the next tagged release.

## Product security commitments (design)

- **Never phone home** on customer images — [`docs/never-phone-home.md`](docs/never-phone-home.md)
- **No customer source or prompts used for training** — no training pipeline in product; contracts must match
- **Air-gap updates** via signed media; unsigned updates refused — [`docs/airgap-updates.md`](docs/airgap-updates.md)
- **Audit logs** for auth, admin actions, and request metadata (full prompt capture off by default)
- **SBOM** generated in CI and via `make sbom` — [`packages/sbom/README.md`](packages/sbom/README.md)
- **Secret scanning** via gitleaks in CI

## Compliance language (important)

AirCode is **designed for air-gapped and regulated environments**.

We do **not** claim SOC 2, ISO 27001, HIPAA, or similar certification unless an independent auditor has issued that attestation. Ask for the questionnaire pack under [`docs/security/`](docs/security/README.md) instead.

## Safe harbor

We welcome good-faith research. Avoid:

- Accessing partner or customer data
- Degrading availability of production design-partner units
- Public disclosure before we confirm a fix or coordinated date

## Prefer private coordination

If you are unsure whether something is a vulnerability, report it privately anyway. Thank you for helping keep AirCode trustworthy.
