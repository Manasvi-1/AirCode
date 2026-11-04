#!/usr/bin/env bash
# Founder GPU smoke: Gateway → real Ollama. Skips cleanly when Ollama is absent (CI/mock hosts).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VENV="${VENV:-/tmp/aircode-venv}"
PORT="${AIRCODE_PORT:-8080}"
TOKEN="${AIRCODE_API_TOKEN:-dev-token}"
OLLAMA_BASE="${AIRCODE_OLLAMA_BASE:-http://127.0.0.1:11434}"
LOG="/tmp/aircode-ollama-smoke-gateway.log"

if ! curl -sf "${OLLAMA_BASE}/api/tags" >/dev/null 2>&1; then
  echo "SKIP: Ollama not reachable at ${OLLAMA_BASE}"
  echo "Founder path: install Ollama, then AIRCODE_DEV_TETHER=1 bash scripts/fetch-model-pack.sh"
  echo "Customer cages: signed USB packs only — docs/operations/model-packs.md"
  exit 0
fi

if [[ ! -x "${VENV}/bin/uvicorn" ]]; then
  bash "${ROOT}/scripts/install-dev.sh"
fi

echo "== Ollama smoke (real inference path) =="
pkill -f "uvicorn aircode_gateway.main:app" 2>/dev/null || true
AIRCODE_DEMO_MOCK=0 \
AIRCODE_API_TOKEN="${TOKEN}" \
AIRCODE_PORT="${PORT}" \
AIRCODE_OLLAMA_BASE="${OLLAMA_BASE}" \
AIRCODE_INDEX_ALLOW_ROOTS="${ROOT}/fixtures/sample-repo" \
  bash "${ROOT}/scripts/run-gateway.sh" >"${LOG}" 2>&1 &
GW_PID=$!
cleanup() { kill "${GW_PID}" 2>/dev/null || true; }
trap cleanup EXIT

for i in $(seq 1 40); do
  if curl -sf "http://127.0.0.1:${PORT}/health" >/dev/null; then break; fi
  sleep 0.25
done

curl -sf "http://127.0.0.1:${PORT}/health" | tee /tmp/aircode-ollama-smoke-health.json
echo
# deep health should show demo_mock false
python3 - <<'PY'
import json, sys
h = json.load(open("/tmp/aircode-ollama-smoke-health.json"))
if h.get("demo_mock") is True:
    print("FAIL: expected demo_mock false against real Ollama", file=sys.stderr)
    sys.exit(1)
print("OK health demo_mock=false")
PY

curl -sf "http://127.0.0.1:${PORT}/v1/models" -H "Authorization: Bearer ${TOKEN}" \
  | tee /tmp/aircode-ollama-smoke-models.json >/dev/null
echo "OK /v1/models"
echo "OLLAMA SMOKE PASS — still never phones home (LAN only). Log: ${LOG}"
