#!/usr/bin/env bash
# Apply a signed AirCode update from offline media. Refuses unsigned bundles.
set -euo pipefail

BUNDLE="${1:-}"
SIG="${2:-${BUNDLE}.sig}"
PUBKEY="${AIRCODE_ROOT_PUBKEY:-/etc/aircode/root.pub}"

if [[ -z "${BUNDLE}" || ! -f "${BUNDLE}" ]]; then
  echo "usage: $0 <aircode-update.tar> [signature]" >&2
  exit 2
fi

if [[ ! -f "${SIG}" ]]; then
  echo "error: refusing unsigned update (missing ${SIG})" >&2
  exit 1
fi

if [[ ! -f "${PUBKEY}" ]]; then
  echo "error: pinned root public key not found at ${PUBKEY}" >&2
  exit 1
fi

if ! command -v cosign >/dev/null 2>&1; then
  echo "error: cosign not installed on appliance" >&2
  exit 1
fi

cosign verify-blob --key "${PUBKEY}" --signature "${SIG}" "${BUNDLE}"
echo "signature ok — extract/install steps are environment-specific (see docs/airgap-updates.md)"
# Intentionally no auto network fetch.
