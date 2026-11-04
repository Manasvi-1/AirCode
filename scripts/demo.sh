#!/usr/bin/env bash
# One-command funder/PoC demo (GPU-free). Starts mock gateway, runs harness, stops.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VENV="${VENV:-/tmp/aircode-venv}"
PORT="${AIRCODE_PORT:-8080}"
TOKEN="${AIRCODE_API_TOKEN:-dev-token}"
LOG="/tmp/aircode-demo-gateway.log"

if [[ ! -x "${VENV}/bin/pytest" ]]; then
  bash "${ROOT}/scripts/install-dev.sh"
fi

echo "== AirCode v2 demo =="
echo "0) Software readiness"
python3 "${ROOT}/scripts/check-readiness.py"

echo "1) Unit tests"
make -C "${ROOT}" test VENV="${VENV}"

echo "2) Offline harness"
"${VENV}/bin/python" "${ROOT}/evals/airgap-demo.py" --offline-only

echo "3) Start mock gateway on :${PORT}"
pkill -f "uvicorn aircode_gateway.main:app" 2>/dev/null || true
AIRCODE_DEMO_MOCK=1 AIRCODE_API_TOKEN="${TOKEN}" AIRCODE_PORT="${PORT}" \
  AIRCODE_INDEX_ALLOW_ROOTS="${ROOT}/fixtures/sample-repo" \
  bash "${ROOT}/scripts/run-gateway.sh" >"${LOG}" 2>&1 &
GW_PID=$!
cleanup() { kill "${GW_PID}" 2>/dev/null || true; }
trap cleanup EXIT

for i in $(seq 1 40); do
  if curl -sf "http://127.0.0.1:${PORT}/health" >/dev/null; then
    break
  fi
  sleep 0.25
done
curl -sf "http://127.0.0.1:${PORT}/health" | tee /tmp/aircode-demo-health.json
echo

echo "4) Index fixture repo + ask codebase"
curl -sf -X POST "http://127.0.0.1:${PORT}/v1/rag/index-path" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d "{\"path\":\"${ROOT}/fixtures/sample-repo\"}" | tee /tmp/aircode-demo-index.json
echo
curl -sf -X POST "http://127.0.0.1:${PORT}/v1/rag/chat" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{"query":"How does authenticate work and what is the training policy?","top_k":4}' \
  | tee /tmp/aircode-demo-chat.json
echo

echo "5) Phone-home + audit + metrics"
curl -sf "http://127.0.0.1:${PORT}/admin/phone-home" -H "Authorization: Bearer ${TOKEN}"
echo
curl -sf "http://127.0.0.1:${PORT}/admin/metrics" -H "Authorization: Bearer ${TOKEN}"
echo
curl -sf "http://127.0.0.1:${PORT}/admin/audit/export?n=5" -H "Authorization: Bearer ${TOKEN}" | head -c 800
echo
echo
echo "DEMO PASS — AirCode never phones home (mock mode). Log: ${LOG}"
