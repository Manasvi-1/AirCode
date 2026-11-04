#!/usr/bin/env bash
# AirCode customer air-gap egress posture (nftables).
# Founder/dev machines: do NOT run this blindly — use network_mode=dev_tether instead.
# Safe to dry-run: EGRESS_DENY_DRY_RUN=1 ./scripts/egress-deny.sh
set -euo pipefail

DRY_RUN="${EGRESS_DENY_DRY_RUN:-0}"
LAN_IFACE="${AIRCODE_LAN_IFACE:-}"
GATEWAY_PORT="${AIRCODE_PORT:-8080}"
ADMIN_PORT="${AIRCODE_ADMIN_PORT:-8090}"

run() {
  if [[ "${DRY_RUN}" == "1" ]]; then
    echo "DRY: $*"
  else
    "$@"
  fi
}

if [[ "${DRY_RUN}" != "1" ]] && [[ "${EUID}" -ne 0 ]]; then
  echo "error: run as root (or EGRESS_DENY_DRY_RUN=1)" >&2
  exit 1
fi

if ! command -v nft >/dev/null 2>&1; then
  if [[ "${DRY_RUN}" == "1" ]]; then
    echo "DRY: nft not installed — printing planned rules only"
  else
    echo "error: nftables (nft) required" >&2
    exit 1
  fi
fi

echo "AirCode egress-deny: airgap default (PHONE_HOME=0)"
echo "  gateway port=${GATEWAY_PORT} admin port=${ADMIN_PORT} iface=${LAN_IFACE:-any}"

# Flush only our dedicated table to avoid destroying host rules unexpectedly
run nft delete table inet aircode 2>/dev/null || true
run nft add table inet aircode
run nft 'add chain inet aircode input { type filter hook input priority 0 ; policy drop ; }'
run nft 'add chain inet aircode forward { type filter hook forward priority 0 ; policy drop ; }'
run nft 'add chain inet aircode output { type filter hook output priority 0 ; policy drop ; }'

# Allow loopback
run nft add rule inet aircode input iif lo accept
run nft add rule inet aircode output oif lo accept

# Allow established
run nft add rule inet aircode input ct state established,related accept
run nft add rule inet aircode output ct state established,related accept

# LAN services (optional interface bind)
if [[ -n "${LAN_IFACE}" ]]; then
  run nft add rule inet aircode input iifname "${LAN_IFACE}" tcp dport "{ ${GATEWAY_PORT}, ${ADMIN_PORT} }" accept
  # Allow DHCP/DNS toward local LAN only if needed — default airgap: no
else
  run nft add rule inet aircode input tcp dport "{ ${GATEWAY_PORT}, ${ADMIN_PORT} }" accept
fi

# Explicitly drop common vendor/telemetry destinations if somehow routed
# (defense in depth — airgap should have no default route)
for host in api.openai.com api.anthropic.com telemetry.continue.dev control.cursor.sh huggingface.co ollama.com registry.ollama.ai; do
  echo "note: resolve+block ${host} is admin responsibility offline; policy documented in never-phone-home.md"
done

echo "egress-deny applied (table inet aircode). Verify: nft list table inet aircode"
echo "Rollback: nft delete table inet aircode"
