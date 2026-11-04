# AirCode Desk

Code - OSS + Continue (or compatible) pointed **only** at the AirCode Gateway.

## Rules

- Anonymous / vendor telemetry **disabled**
- `apiBase` must be the appliance LAN URL (never cloud model providers)
- See `continue/config.json` for the shipped template

## Install (dev laptop → appliance)

1. Install Continue in VS Code / Code - OSS.
2. Copy `continue/config.json` to `~/.continue/config.json` (merge carefully).
3. Set `AIRCODE_GATEWAY` host/port to your appliance.
4. Set the same API token as `AIRCODE_API_TOKEN` on the gateway.

## License

MIT for config examples in this folder.
