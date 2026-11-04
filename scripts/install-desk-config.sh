#!/usr/bin/env bash
# Install AirCode Desk Continue config (telemetry off, local gateway only).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="${ROOT}/apps/desk/continue/config.json"
DEST_DIR="${CONTINUE_DIR:-${HOME}/.continue}"
DEST="${DEST_DIR}/config.json"
GATEWAY="${AIRCODE_GATEWAY_BASE:-http://127.0.0.1:8080/v1}"
TOKEN="${AIRCODE_API_TOKEN:-dev-token-change-me}"

mkdir -p "${DEST_DIR}"
tmp="$(mktemp)"
python3 - "${SRC}" "${tmp}" "${GATEWAY}" "${TOKEN}" <<'PY'
import json, sys
src, dst, base, token = sys.argv[1:5]
data = json.load(open(src, encoding="utf-8"))
assert data.get("ALLOW_ANONYMOUS_TELEMETRY") is False
for key in ("models",):
    for m in data.get(key, []):
        m["apiBase"] = base
        m["apiKey"] = token
if "tabAutocompleteModel" in data:
    data["tabAutocompleteModel"]["apiBase"] = base
    data["tabAutocompleteModel"]["apiKey"] = token
if "embeddingsProvider" in data:
    data["embeddingsProvider"]["apiBase"] = base
    data["embeddingsProvider"]["apiKey"] = token
json.dump(data, open(dst, "w", encoding="utf-8"), indent=2)
print("wrote", dst)
PY
if [[ -f "${DEST}" && "${FORCE:-0}" != "1" ]]; then
  echo "exists: ${DEST} — writing ${DEST}.aircode.json (set FORCE=1 to overwrite)"
  cp "${tmp}" "${DEST}.aircode.json"
else
  cp "${tmp}" "${DEST}"
fi
rm -f "${tmp}"
grep -q '"ALLOW_ANONYMOUS_TELEMETRY": false' "${DEST}" 2>/dev/null \
  || grep -q '"ALLOW_ANONYMOUS_TELEMETRY": false' "${DEST}.aircode.json"
echo "Desk config ready. Point VS Code / Code - OSS Continue at local gateway only."
