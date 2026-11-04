#!/usr/bin/env bash
# Founder / PoC host: create venv and install gateway deps (GPU-free OK).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VENV="${VENV:-/tmp/aircode-venv}"
python3 -m venv "${VENV}"
"${VENV}/bin/pip" install -U pip
"${VENV}/bin/pip" install -r "${ROOT}/apps/gateway/requirements-dev.txt"
echo "OK: venv at ${VENV}"
echo "Next: make test VENV=${VENV}"
echo "Demo:  bash ${ROOT}/scripts/demo.sh"
