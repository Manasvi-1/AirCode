# AirCode Admin

Local operator console (static) for seats, model pack status, network mode, audit export, readiness, and phone-home probe.

## Serve

```bash
# Via PoC stack (recommended)
make poc-up
# → http://127.0.0.1:8090

# Standalone
python3 -m http.server 8090 --directory apps/admin/static --bind 127.0.0.1
```

Default token matches gateway local default: **`dev-token`**.

## Gateway surfaces used

| Path | Role |
|---|---|
| `GET /admin/status` · `/admin/policy` · `/admin/readiness` | Appliance status |
| `GET /admin/phone-home` · `/admin/security/phone-home-probe` | Never-phone-home proof |
| `GET /health/deep` | Unauthenticated deep health |
| `GET /admin/models` · `/admin/metrics` | Pack / runtime + counters |
| `GET|POST /admin/seats` | Local seats |
| `GET /admin/audit/export` | Audit tail (metadata by default) |

Serve behind appliance nginx/caddy on the management port — not public internet.
