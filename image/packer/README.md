# Image bake (stub — deferred past v1.0 software MVP)

Target: Ubuntu 24.04 LTS Server + NVIDIA drivers + AirCode stack.

**v1.0 decision:** ship software stack + overlay flags/tests; full Packer bake waits for AC-Dev hardware.  
See `docs/DECISIONS-v1.md`.

Bootstrap path until then: `scripts/install-dev.sh` + `docker compose` / bare Ollama on PoC host.

Customer bake **must** (when implemented):

1. Set `PHONE_HOME=0` (see `rootfs-overlay/etc/aircode/phone-home.env`)
2. Disable automatic apt/cloud phone-home services
3. UFW/nftables default-deny; allow only LAN gateway + admin ports (`scripts/egress-deny.sh`)
4. LUKS full-disk encryption
