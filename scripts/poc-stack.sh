#!/usr/bin/env bash
# Docker-free PoC stack: Gateway (:8080) + Admin (:8090) + Desk Web (:8091).
# GPU-free mock by default. Ctrl+C stops all children.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VENV="${VENV:-/tmp/aircode-venv}"
TOKEN="${AIRCODE_API_TOKEN:-dev-token}"
PORT="${AIRCODE_PORT:-8080}"
ADMIN_PORT="${AIRCODE_ADMIN_PORT:-8090}"
DESK_PORT="${AIRCODE_DESK_WEB_PORT:-8091}"
GW_LOG="${AIRCODE_POC_GW_LOG:-/tmp/aircode-poc-gateway.log}"
ADMIN_LOG="${AIRCODE_POC_ADMIN_LOG:-/tmp/aircode-poc-admin.log}"
DESK_LOG="${AIRCODE_POC_DESK_LOG:-/tmp/aircode-poc-desk-web.log}"

if [[ ! -x "${VENV}/bin/uvicorn" ]]; then
  bash "${ROOT}/scripts/install-dev.sh"
fi

PIDS=()
cleanup() {
  local pid
  for pid in "${PIDS[@]:-}"; do
    kill "${pid}" 2>/dev/null || true
  done
}
trap cleanup EXIT INT TERM

echo "== AirCode PoC stack (no Docker required) =="
echo "Token default: ${TOKEN}"
echo "Gateway → http://127.0.0.1:${PORT}"
echo "Admin   → http://127.0.0.1:${ADMIN_PORT}"
echo "Desk Web→ http://127.0.0.1:${DESK_PORT}"
echo

# Free ports if stale processes linger from prior demos
pkill -f "uvicorn aircode_gateway.main:app" 2>/dev/null || true
pkill -f "http.server ${ADMIN_PORT}" 2>/dev/null || true
pkill -f "http.server ${DESK_PORT}" 2>/dev/null || true
sleep 0.2

AIRCODE_DEMO_MOCK="${AIRCODE_DEMO_MOCK:-1}" \
AIRCODE_API_TOKEN="${TOKEN}" \
AIRCODE_PORT="${PORT}" \
AIRCODE_CORS_ORIGINS="${AIRCODE_CORS_ORIGINS:-http://127.0.0.1:8090,http://localhost:8090,http://127.0.0.1:8091,http://localhost:8091}" \
AIRCODE_INDEX_ALLOW_ROOTS="${AIRCODE_INDEX_ALLOW_ROOTS:-${ROOT}/fixtures/sample-repo}" \
  bash "${ROOT}/scripts/run-gateway.sh" >"${GW_LOG}" 2>&1 &
PIDS+=($!)

python3 -m http.server "${ADMIN_PORT}" --directory "${ROOT}/apps/admin/static" --bind 127.0.0.1 \
  >"${ADMIN_LOG}" 2>&1 &
PIDS+=($!)

python3 -m http.server "${DESK_PORT}" --directory "${ROOT}/apps/desk-web" --bind 127.0.0.1 \
  >"${DESK_LOG}" 2>&1 &
PIDS+=($!)

for i in $(seq 1 50); do
  if curl -sf "http://127.0.0.1:${PORT}/health" >/dev/null; then
    break
  fi
  sleep 0.2
done

curl -sf "http://127.0.0.1:${PORT}/health" | python3 -m json.tool
echo
curl -sf -o /dev/null -w "Admin HTTP %{http_code}\n" "http://127.0.0.1:${ADMIN_PORT}/"
curl -sf -o /dev/null -w "Desk  HTTP %{http_code}\n" "http://127.0.0.1:${DESK_PORT}/"
echo
echo "Stack UP. Open Admin / Desk Web; Gateway mock=${AIRCODE_DEMO_MOCK:-1}."
echo "Real Ollama later:"
echo "  AIRCODE_DEMO_MOCK=0 AIRCODE_OLLAMA_BASE=http://127.0.0.1:11434 bash scripts/poc-stack.sh"
echo "Logs: ${GW_LOG} · ${ADMIN_LOG} · ${DESK_LOG}"
echo "Press Ctrl+C to stop."

wait
