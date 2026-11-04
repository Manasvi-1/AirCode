# Network modes

| Mode | Behavior |
|---|---|
| **airgap** (default) | No default route; LAN only; updates via signed USB/offline media |
| **allowlisted_sync** | Customer-defined proxy for signed update manifests only — never code or prompts |
| **dev_tether** | Founder build machines only — **not shipped** in customer images |

Gateway env: `AIRCODE_NETWORK_MODE=airgap|allowlisted_sync|dev_tether`
