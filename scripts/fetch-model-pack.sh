#!/usr/bin/env bash
# fetch-model-pack.sh — FOUNDER / DEV_TETHER ONLY
#
# Pulls Ollama tags listed in a models/packs/*.manifest.json.
# NEVER install or invoke this on customer air-gap images.
# Customer cages must apply signed offline USB packs (see docs/operations/model-packs.md).
#
# Requires:
#   AIRCODE_DEV_TETHER=1
#   ollama on PATH
#
# Usage:
#   AIRCODE_DEV_TETHER=1 bash scripts/fetch-model-pack.sh
#   AIRCODE_DEV_TETHER=1 bash scripts/fetch-model-pack.sh qwen25-coder-14b

set -euo pipefail

if [[ "${AIRCODE_DEV_TETHER:-}" != "1" ]]; then
  cat >&2 <<'EOF'
error: refusing to fetch models.

This script is for founder/dev_tether machines only.
Customer air-gap images must NOT pull from public model hosts.

  export AIRCODE_DEV_TETHER=1   # on a tethered founder box, then re-run

See docs/operations/model-packs.md
EOF
  exit 2
fi

if [[ "${AIRCODE_NETWORK_MODE:-}" == "airgap" ]]; then
  echo "error: AIRCODE_NETWORK_MODE=airgap — refuse public model fetch" >&2
  exit 2
fi

if ! command -v ollama >/dev/null 2>&1; then
  echo "error: ollama not on PATH (install on founder box first)" >&2
  exit 1
fi

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PACKS_DIR="${ROOT}/models/packs"
PACK_ID="${1:-qwen25-coder-14b}"
MANIFEST="${PACKS_DIR}/${PACK_ID}.manifest.json"

if [[ ! -f "${MANIFEST}" ]]; then
  echo "error: manifest not found: ${MANIFEST}" >&2
  exit 1
fi

echo "WARNING: founder/dev_tether fetch — not for customer images" >&2
echo "manifest: ${MANIFEST}" >&2

# Extract ollama_tag (or name) via python — no jq dependency
mapfile -t TAGS < <(python3 - "${MANIFEST}" <<'PY'
import json, sys
m = json.load(open(sys.argv[1], encoding="utf-8"))
for model in m.get("models", []):
    tag = (model.get("ollama_tag") or model.get("name") or "").strip()
    if tag:
        print(tag)
PY
)

if [[ ${#TAGS[@]} -eq 0 ]]; then
  echo "error: no ollama_tag/name entries in manifest" >&2
  exit 1
fi

for tag in "${TAGS[@]}"; do
  echo "==> ollama pull ${tag}" >&2
  ollama pull "${tag}"
done

echo "ok: pulled ${#TAGS[@]} tag(s) for pack ${PACK_ID}" >&2
echo "Next: run gateway with AIRCODE_DEMO_MOCK=0, or build a USB pack (docs/operations/model-packs.md)." >&2
