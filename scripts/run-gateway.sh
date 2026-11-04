#!/usr/bin/env bash
# Run AirCode Gateway (defaults to demo mock — no Ollama required).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VENV="${VENV:-/tmp/aircode-venv}"
export AIRCODE_PHONE_HOME="${AIRCODE_PHONE_HOME:-0}"
export AIRCODE_NETWORK_MODE="${AIRCODE_NETWORK_MODE:-airgap}"
export AIRCODE_API_TOKEN="${AIRCODE_API_TOKEN:-dev-token}"
export AIRCODE_DEMO_MOCK="${AIRCODE_DEMO_MOCK:-1}"
export AIRCODE_AUDIT_PATH="${AIRCODE_AUDIT_PATH:-/tmp/aircode-audit.jsonl}"
export AIRCODE_RAG_PATH="${AIRCODE_RAG_PATH:-/tmp/aircode-lancedb}"
export AIRCODE_SEATS_PATH="${AIRCODE_SEATS_PATH:-/tmp/aircode-seats.json}"
export AIRCODE_INDEX_ALLOW_ROOTS="${AIRCODE_INDEX_ALLOW_ROOTS:-${ROOT}/fixtures/sample-repo}"
export AIRCODE_OLLAMA_BASE="${AIRCODE_OLLAMA_BASE:-http://127.0.0.1:11434}"

if [[ ! -x "${VENV}/bin/uvicorn" ]]; then
  bash "${ROOT}/scripts/install-dev.sh"
fi

cd "${ROOT}/apps/gateway"
UV_ARGS=(aircode_gateway.main:app --host 127.0.0.1 --port "${AIRCODE_PORT:-8080}")
if [[ -n "${AIRCODE_TLS_CERT:-}" && -n "${AIRCODE_TLS_KEY:-}" ]]; then
  UV_ARGS+=(--ssl-certfile "${AIRCODE_TLS_CERT}" --ssl-keyfile "${AIRCODE_TLS_KEY}")
  echo "TLS enabled"
fi
exec "${VENV}/bin/uvicorn" "${UV_ARGS[@]}"
