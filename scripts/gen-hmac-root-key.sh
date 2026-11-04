#!/usr/bin/env bash
# Founder bootstrap HMAC root key for offline update signing (NOT production cosign).
set -euo pipefail
OUT="${1:-/tmp/aircode-root.hmac}"
umask 077
openssl rand -hex 32 > "${OUT}"
chmod 600 "${OUT}"
echo "wrote ${OUT} — keep offline; never commit"
