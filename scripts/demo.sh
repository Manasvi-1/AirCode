#!/usr/bin/env bash
# One-command funder/PoC demo (GPU-free). Starts mock gateway, runs harness, stops.
# Documents the real-Ollama path without requiring a GPU in CI/dev agents.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VENV="${VENV:-/tmp/aircode-venv}"
PORT="${AIRCODE_PORT:-8080}"
TOKEN="${AIRCODE_API_TOKEN:-dev-token}"
LOG="/tmp/aircode-demo-gateway.log"

if [[ ! -x "${VENV}/bin/pytest" ]]; then
  bash "${ROOT}/scripts/install-dev.sh"
fi

echo "== AirCode demo (mock / GPU-free) =="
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
  AIRCODE_CORS_ORIGINS="http://127.0.0.1:8090,http://localhost:8090,http://127.0.0.1:8091,http://localhost:8091" \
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

echo "4) Index fixture repo + ask codebase (citations)"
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
python3 - <<'PY'
import json, sys
chat = json.load(open("/tmp/aircode-demo-chat.json"))
cites = chat.get("citations") or []
if not cites:
    print("FAIL: expected citations on /v1/rag/chat", file=sys.stderr)
    sys.exit(1)
print(f"OK citations={len(cites)}")
PY

echo "5) Phone-home + probe + deep health + readiness + audit"
curl -sf "http://127.0.0.1:${PORT}/admin/phone-home" -H "Authorization: Bearer ${TOKEN}"
echo
curl -sf "http://127.0.0.1:${PORT}/admin/security/phone-home-probe" -H "Authorization: Bearer ${TOKEN}" \
  | tee /tmp/aircode-demo-probe.json
echo
curl -sf "http://127.0.0.1:${PORT}/health/deep" | tee /tmp/aircode-demo-deep.json
echo
curl -sf "http://127.0.0.1:${PORT}/admin/readiness" -H "Authorization: Bearer ${TOKEN}" \
  | tee /tmp/aircode-demo-readiness.json
echo
curl -sf "http://127.0.0.1:${PORT}/admin/metrics" -H "Authorization: Bearer ${TOKEN}"
echo
curl -sf "http://127.0.0.1:${PORT}/admin/audit/export?n=5" -H "Authorization: Bearer ${TOKEN}" | head -c 800
echo
echo

echo "6) Static Admin + Desk Web smoke (ephemeral servers)"
ADMIN_PORT=18090 DESK_PORT=18091
python3 -m http.server "${ADMIN_PORT}" --directory "${ROOT}/apps/admin/static" --bind 127.0.0.1 >/tmp/aircode-demo-admin.log 2>&1 &
ADMIN_PID=$!
python3 -m http.server "${DESK_PORT}" --directory "${ROOT}/apps/desk-web" --bind 127.0.0.1 >/tmp/aircode-demo-desk.log 2>&1 &
DESK_PID=$!
cleanup_ui() { kill "${ADMIN_PID}" "${DESK_PID}" 2>/dev/null || true; cleanup; }
trap cleanup_ui EXIT
sleep 0.3
curl -sf -o /dev/null -w "Admin %{http_code}\n" "http://127.0.0.1:${ADMIN_PORT}/"
curl -sf -o /dev/null -w "Desk  %{http_code}\n" "http://127.0.0.1:${DESK_PORT}/"
# CORS: Origin must match AIRCODE_CORS_ORIGINS (8091 desk-web), not the ephemeral smoke port
curl -sf -H "Origin: http://127.0.0.1:8091" -D /tmp/aircode-demo-cors.txt -o /tmp/aircode-demo-cors-body.json \
  "http://127.0.0.1:${PORT}/health"
grep -qi 'access-control-allow-origin: http://127.0.0.1:8091' /tmp/aircode-demo-cors.txt
echo "OK CORS desk-web origin"

echo
echo "DEMO PASS — AirCode never phones home (mock mode). Log: ${LOG}"
echo
echo "--- Real Ollama path (founder GPU host; not run in this demo) ---"
echo "1. Install Ollama; pull packs (dev tether only — never on customer air-gap images):"
echo "     AIRCODE_DEV_TETHER=1 bash scripts/fetch-model-pack.sh"
echo "   or: ollama pull qwen2.5-coder:14b && ollama pull nomic-embed-text"
echo "2. Run gateway without mock:"
echo "     AIRCODE_DEMO_MOCK=0 AIRCODE_OLLAMA_BASE=http://127.0.0.1:11434 \\"
echo "       AIRCODE_API_TOKEN=${TOKEN} bash scripts/run-gateway.sh"
echo "3. Full UI stack without Docker:"
echo "     AIRCODE_DEMO_MOCK=0 bash scripts/poc-stack.sh"
echo "4. Customer cages: apply signed USB model packs only — docs/operations/model-packs.md"
echo "Do not claim SOC 2 / HIPAA / ISO. Say: designed for air-gapped and regulated environments."
