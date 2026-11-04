#!/usr/bin/env bash
# Build offline software release tarball (no .git, no weights, no venv).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VER="$(tr -d '[:space:]' < "${ROOT}/VERSION")"
OUT="${1:-/tmp/aircode-software-${VER}.tar.gz}"
STAGE="$(mktemp -d)"
trap 'rm -rf "${STAGE}"' EXIT

mkdir -p "${STAGE}/aircode"
rsync -a \
  --exclude '.git' \
  --exclude '.venv' \
  --exclude '__pycache__' \
  --exclude '.ruff_cache' \
  --exclude '.pytest_cache' \
  --exclude '*.gguf' \
  --exclude '*.safetensors' \
  "${ROOT}/" "${STAGE}/aircode/"

# Embed readiness stamp
python3 "${ROOT}/scripts/check-readiness.py" > "${STAGE}/aircode/READINESS.json"
tar -C "${STAGE}" -czf "${OUT}" aircode
echo "release: ${OUT}"
python3 - <<PY
import hashlib, pathlib
p = pathlib.Path("${OUT}")
print("sha256", hashlib.sha256(p.read_bytes()).hexdigest())
PY
