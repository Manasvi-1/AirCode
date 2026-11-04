# Never Phone Home — Hard Product Rule

**Product:** AirCode  
**Status:** Sacred — breaking this kills the company  
**Applies to:** All customer images, Desk configs we ship, Admin, Gateway, model runtime wrappers  

---

## Rule

Customer-facing AirCode **must not** initiate network connections to AirCode founder servers, model vendor clouds, analytics providers, crash reporters, marketplace APIs, or any destination outside the customer-approved network mode.

**Compile-time / image flag:** `PHONE_HOME=0` on all customer builds.

---

## What “phone home” means here

Forbidden without explicit customer-controlled allowlist (and never for prompts/code):

- Telemetry, usage analytics, feature flags from vendor cloud  
- Automatic model downloads from the public internet inside air-gap mode  
- License “heartbeat” to founder infrastructure  
- Crash dumps / stack traces uploaded off-box  
- IDE extension marketplace calls that exfiltrate repo context  
- Silent DNS/HTTP checks to vendor domains  

Allowed only in documented modes:

| Mode | Allowed egress |
|---|---|
| Air-gap (default) | **None** (LAN to appliance only; no default route) |
| Allowlisted sync | Customer-defined proxy for **signed update manifest fetch only** |
| Dev tether | Founder build machines — **not shipped** |

---

## Engineering requirements

1. **Desk:** Ship Continue (or successor) with anonymous telemetry **disabled**; pin config that points only at the appliance API base URL.  
2. **Gateway / Admin:** No outbound HTTP clients to non-customer destinations in customer builds.  
3. **Image bake:** Disable automatic `apt` network to public mirrors on customer units; offline mirrors / signed USB only.  
4. **CI:** Regression test — customer rootfs/overlay must contain `PHONE_HOME=0`; grep deny-list of vendor telemetry hosts; hardware test confirms egress deny.  
5. **Updates:** Apply path verifies `cosign` signature against **pinned root key** before any install.  
6. **Docs:** Never instruct customers to `curl | bash` from the public internet on production appliances.  
7. **Support:** Never ask customers to upload raw source trees to founder cloud.

---

## Human process requirements

- Any PR that adds an HTTP client, DNS check, or third-party SDK gets a **threat-model note**.  
- Product marketing may say “never phones home” only while this rule and tests hold.  
- If a dependency phones home by default, either patch/disable it or **do not ship it**.

---

## Exceptions

None for customer images.

Temporary founder-unit egress for building models/docs is allowed on **dev tether** machines labeled as non-customer.

---

## Verification checklist (release)

- [ ] `PHONE_HOME=0` present in image metadata  
- [ ] No default route in air-gap mode smoke test  
- [ ] Packet capture / firewall log shows no unexpected destinations during Desk demo  
- [ ] Continue (or agent) telemetry flag false  
- [ ] Update apply rejects unsigned bundle  

---

## One-line reminder

**If the box talks to us, we failed.**
