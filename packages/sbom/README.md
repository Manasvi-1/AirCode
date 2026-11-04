# SBOM helpers

CI generates an SPDX SBOM via Syft (see `.github/workflows/ci.yml`).

Local (offline, no Syft required):

```bash
python3 packages/sbom/generate.py -o /tmp/aircode-sbom.spdx.json
# or: make sbom
```

If Syft is installed on a founder build machine:

```bash
syft dir:. -o spdx-json > sbom.spdx.json
```

Store SBOMs with signed releases — never with model weights in git.
