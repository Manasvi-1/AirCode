## Summary

<!-- What changed and why (1–3 bullets). -->

## Type

- [ ] Fix
- [ ] Feature
- [ ] Docs
- [ ] Image / security control
- [ ] CI / chore

## Checklist

- [ ] Self-review done (solo founder OK)
- [ ] CI jobs expected to pass (`lint-test`, `gitleaks`, `sbom`)
- [ ] No secrets, tokens, customer data, or model weights in this PR
- [ ] Docs updated if operator-facing behavior changed
- [ ] **Threat-model note** added/updated if this touches network, egress, export, auth, or updates  
      (link or paste short note; see `docs/threat-model.md`)
- [ ] Never-phone-home rule respected (`docs/never-phone-home.md`) — no new vendor egress on customer paths
- [ ] No certification claims (SOC 2 / HIPAA / ISO) introduced

## Test plan

<!-- Commands or manual steps. For air-gap-sensitive changes: how you verified no unexpected egress. -->

```bash
make ci-local VENV=/tmp/aircode-venv
```

## Risk

- [ ] Low
- [ ] Medium — say why
- [ ] High — require explicit approval note
