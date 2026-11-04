#!/usr/bin/env bash
# Sign an AirCode update bundle with cosign (offline key preferred).
set -euo pipefail

BUNDLE="${1:-}"
KEY="${COSIGN_KEY:-}"

if [[ -z "${BUNDLE}" || ! -f "${BUNDLE}" ]]; then
  echo "usage: $0 <aircode-update.tar>" >&2
  exit 2
fi

if [[ -z "${KEY}" ]]; then
  echo "error: set COSIGN_KEY to offline key path (never commit keys)" >&2
  exit 2
fi

if ! command -v cosign >/dev/null 2>&1; then
  echo "error: cosign not installed" >&2
  exit 1
fi

cosign sign-blob --key "${KEY}" --output-signature "${BUNDLE}.sig" "${BUNDLE}"
sha256sum "${BUNDLE}" > "${BUNDLE}.sha256"
echo "signed: ${BUNDLE}.sig"
