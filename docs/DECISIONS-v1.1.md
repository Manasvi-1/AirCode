# AirCode v1.1 — Full software appliance kit

**Date:** 2026-11-05 (Asia/Calcutta)  
**Trigger:** “build fully” after v1.0 demo MVP

## Decision

Ship **everything that does not require physical GPU hardware or GitHub Connect**:
image/rootfs assembly scripts, host harden checklist, optional LAN TLS, SBOM generator,
desk config installer, compose profiles, richer overlay + tests. Still **no** ConnectScm/push.

## Still not claimed as done

- Running Packer against real Ubuntu ISO on this agent VM  
- Production cosign root key ceremony  
- NVIDIA driver / model weight distribution  
- GitHub remote visibility for `Manasvi-1/AirCode`
