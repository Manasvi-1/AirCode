# SBOM helpers

CI generates an SPDX SBOM via Syft (see `.github/workflows/ci.yml`).

Local:

```bash
# if syft installed
syft dir:. -o spdx-json > sbom.spdx.json
```

Store SBOMs with signed releases — never with model weights in git.
