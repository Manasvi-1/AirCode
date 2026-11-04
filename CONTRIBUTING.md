# Contributing to AirCode

AirCode is a **private** monorepo during bootstrap. External contributions are not solicited. This document is the working agreement for the founder and any future collaborators with repo access.

## Ground rules

1. **Never phone home** on customer paths — see [`docs/never-phone-home.md`](docs/never-phone-home.md).
2. **No secrets** in git: tokens, keys, `.env`, customer source, partner data, or model weights.
3. Changes that touch **network, egress, export, auth, or updates** need a short threat-model note in the PR (link or paste; see [`docs/threat-model.md`](docs/threat-model.md)).
4. Prefer PRs into `main` with CI green (`lint-test`, `gitleaks`, `sbom`).
5. Do not claim SOC 2 / HIPAA / ISO in docs or marketing copy.

## Local checks

```bash
make help
make install VENV=/tmp/aircode-venv
make ci-local VENV=/tmp/aircode-venv
# or individually:
make lint test phonehome-check readiness VENV=/tmp/aircode-venv
```

GPU-free demo path:

```bash
bash scripts/install-dev.sh
bash scripts/demo.sh
```

## Commit style

Conventional commits preferred:

- `feat:` · `fix:` · `docs:` · `chore:` · `security:` · `ci:` · `test:`

Keep commits focused. Sign commits when collaborating (`git commit -s`) if a DCO is required later.

## PR expectations

Use the pull request template. Checklist highlights:

- Self-review (solo founder OK)
- No secrets / weights / customer data
- Docs updated when operator-facing behavior changes
- Phone-home rule respected

## Security reports

Do **not** use public issues for vulnerabilities. Follow [`SECURITY.md`](SECURITY.md).

## Conduct

Be respectful. See [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).
