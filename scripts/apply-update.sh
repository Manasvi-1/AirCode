#!/usr/bin/env bash
# Apply a signed AirCode update from offline media. Refuses unsigned bundles.
# Dry-run (verify only): AIRCODE_UPDATE_DRY_RUN=1 ./scripts/apply-update.sh bundle.tar
set -euo pipefail

BUNDLE="${1:-}"
SIG="${2:-${BUNDLE}.sig}"
PUBKEY="${AIRCODE_ROOT_PUBKEY:-/etc/aircode/root.pub}"
DRY_RUN="${AIRCODE_UPDATE_DRY_RUN:-0}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VERIFY_PY="${ROOT}/scripts/verify-update.py"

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

# Prefer Python verifier (HMAC bootstrap + optional cosign). No network.
if [[ -f "${VERIFY_PY}" ]]; then
  python3 "${VERIFY_PY}" --bundle "${BUNDLE}" --sig "${SIG}" --key "${PUBKEY}"
elif command -v cosign >/dev/null 2>&1; then
  cosign verify-blob --key "${PUBKEY}" --signature "${SIG}" "${BUNDLE}"
else
  echo "error: neither verify-update.py nor cosign available" >&2
  exit 1
fi

echo "signature ok"
if [[ "${DRY_RUN}" == "1" ]]; then
  echo "dry-run: not extracting or installing"
  exit 0
fi

echo "signature ok — extract/install steps are environment-specific (see docs/airgap-updates.md)"
# Intentionally no auto network fetch.
