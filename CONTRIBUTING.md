# Contributing to AirCode

Private monorepo. External contributions are not solicited during bootstrap.

## If/when public components exist

1. Fork → PR against `main`.
2. Sign DCO: add `Signed-off-by: Name <email>` to each commit (`git commit -s`).
3. No secrets, customer data, or model weights in PRs.
4. Any change touching network, egress, export, auth, or updates needs a threat-model note.
5. Never-phone-home rule is non-negotiable for customer paths.

## Local checks

```bash
make test
make lint
```

## Commit style

Conventional commits preferred: `feat:`, `fix:`, `docs:`, `chore:`, `security:`.
