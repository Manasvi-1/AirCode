# Image bake (stub)

Target: Ubuntu 24.04 LTS Server + NVIDIA drivers + AirCode stack.

Bootstrap path: scripted install on AC-Dev / AC-PoC rather than full Packer on day 1.

Customer bake **must**:

1. Set `PHONE_HOME=0` (see `rootfs-overlay/etc/aircode/phone-home.env`)
2. Disable automatic apt/cloud phone-home services
3. UFW default-deny; allow only LAN gateway + admin ports
4. LUKS full-disk encryption
