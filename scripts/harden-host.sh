#!/usr/bin/env bash
# Apply AirCode host hardening checklist (customer air-gap).
# DRY_RUN=1 (default) prints actions only.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DRY_RUN="${DRY_RUN:-1}"
LIST="${ROOT}/image/rootfs-overlay/etc/aircode/disable-phone-home.list"
SYSCTL="${ROOT}/image/rootfs-overlay/etc/aircode/sysctl-airgap.conf"

run() {
  if [[ "${DRY_RUN}" == "1" ]]; then
    echo "DRY: $*"
  else
    "$@"
  fi
}

echo "AirCode harden-host (PHONE_HOME=0) dry_run=${DRY_RUN}"

if [[ -f /etc/aircode/phone-home.env ]] || [[ "${DRY_RUN}" == "1" ]]; then
  run mkdir -p /etc/aircode
  run cp "${ROOT}/image/rootfs-overlay/etc/aircode/phone-home.env" /etc/aircode/phone-home.env
fi

while IFS= read -r unit || [[ -n "${unit}" ]]; do
  [[ -z "${unit}" || "${unit}" =~ ^# ]] && continue
  if command -v systemctl >/dev/null 2>&1; then
    run systemctl disable --now "${unit}" 2>/dev/null || true
    run systemctl mask "${unit}" 2>/dev/null || true
  else
    echo "note: systemctl missing — would mask ${unit}"
  fi
done < "${LIST}"

if [[ -f "${SYSCTL}" ]]; then
  run cp "${SYSCTL}" /etc/sysctl.d/99-aircode-airgap.conf
  if command -v sysctl >/dev/null 2>&1 && [[ "${DRY_RUN}" != "1" ]]; then
    sysctl --system || true
  else
    echo "DRY/note: apply sysctl from ${SYSCTL}"
  fi
fi

echo "harden-host done. Next: EGRESS_DENY_DRY_RUN=1 bash scripts/egress-deny.sh"
