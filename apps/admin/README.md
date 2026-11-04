# AirCode Admin (stub)

Local operator console for seats, model pack status, audit export, network mode, and offline updates.

v0.1 ships a static stub that documents the intended surface. The Gateway already exposes:

- `GET /admin/audit/export`
- `GET /admin/phone-home`
- `GET /health`

Serve `static/` behind the appliance nginx/caddy on the management port (not public internet).
