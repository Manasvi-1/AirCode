#!/usr/bin/env bash
# Assemble AirCode rootfs overlay tarball for USB/offline apply (no network).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${1:-/tmp/aircode-rootfs-overlay.tgz}"
STAGE="$(mktemp -d)"
trap 'rm -rf "${STAGE}"' EXIT

mkdir -p "${STAGE}/etc/aircode" "${STAGE}/etc/systemd/system" "${STAGE}/opt/aircode"
cp -a "${ROOT}/image/rootfs-overlay/." "${STAGE}/"
# Stamp version
cp "${ROOT}/VERSION" "${STAGE}/etc/aircode/VERSION"
grep -q 'PHONE_HOME=0' "${STAGE}/etc/aircode/phone-home.env"

tar -C "${STAGE}" -czf "${OUT}" .
echo "baked: ${OUT}"
tar -tzf "${OUT}" | head -n 40
