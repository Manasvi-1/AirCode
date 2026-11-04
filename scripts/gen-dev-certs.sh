#!/usr/bin/env bash
# Generate self-signed LAN TLS certs for optional gateway HTTPS (dev/PoC only).
set -euo pipefail
OUT="${1:-/tmp/aircode-certs}"
mkdir -p "${OUT}"
CN="${AIRCODE_TLS_CN:-aircode.local}"
openssl req -x509 -newkey rsa:2048 -sha256 -days 825 -nodes \
  -keyout "${OUT}/gateway.key" \
  -out "${OUT}/gateway.crt" \
  -subj "/CN=${CN}/O=AirCode/OU=PoC" \
  -addext "subjectAltName=DNS:${CN},DNS:localhost,IP:127.0.0.1" 2>/dev/null \
  || openssl req -x509 -newkey rsa:2048 -sha256 -days 825 -nodes \
       -keyout "${OUT}/gateway.key" \
       -out "${OUT}/gateway.crt" \
       -subj "/CN=${CN}/O=AirCode/OU=PoC"
chmod 600 "${OUT}/gateway.key"
echo "certs: ${OUT}/gateway.crt ${OUT}/gateway.key"
echo "Run: AIRCODE_TLS_CERT=${OUT}/gateway.crt AIRCODE_TLS_KEY=${OUT}/gateway.key bash scripts/run-gateway.sh"
