# AirCode — Discovery Call Script

**Length:** 25–30 minutes  
**Goal:** Confirm air-gap / no-egress pain and current DIY — **not** a product dump  
**Hard limit:** **5 questions** (below). Listen more than you talk.

---

## Opening (2 min)

> I’m Manasvi — building **AirCode**, an air-gapped coding & docs appliance for teams that can’t send source to cloud agents. I’m not selling today. I want to understand how you handle coding AI under your security constraints.

Confirm: their role, team size, and whether Security is in the room or should be later.

---

## Five questions (only these)

1. **Policy:** Have you banned or restricted Copilot, Cursor, or similar cloud coding agents for any repos? What drove that (CISO, compliance, customer contracts, data residency)?

2. **Workaround:** What do developers do today instead — nothing, shadow ChatGPT, DIY Ollama/Continue, Tabnine/other enterprise, VPN exceptions?

3. **Boundary:** For your highest-sensitivity code or docs, is the requirement true air-gap (no egress), allowlisted proxy, or “VPC private SaaS is enough”?

4. **Owner:** If a physical or dedicated GPU appliance showed up, who would own it — Platform, IT, Security, or a business unit? What usually kills appliance trials?

5. **Next proof:** What would a 2-week PoC need to show for Eng **and** Security to take a pilot seriously? (Ask for a concrete success metric.)

---

## Optional probes (only if time; do not count as replacing the five)

- Internal tools vs core product repo comfort for first wedge  
- Existing GPU / cage capacity  
- Questionnaire / vendor security process length  

---

## What you must not do on this call

- Claim SOC 2 / HIPAA / ISO certified  
- Pitch custom silicon  
- Promise JetBrains parity or frontier-model quality offline  
- Quote multi-year enterprise pricing under pressure  
- Ask them to send proprietary source to you  

---

## Close (2 min)

> Thanks — this matches / doesn’t match the problem AirCode targets. If useful, I can share a one-page PoC outline and a short offline demo video. Would you introduce me to Security for a follow-up, or prefer a cage/on-site slot next month?

**Log immediately** in `icp-30-orgs.csv`: `banned_cloud_agents`, `diy_today`, `next_step`.

---

## Score after the call

| Signal | Strong fit | Weak fit |
|---|---|---|
| Cloud agents banned/restricted | Yes, enforced | “We’re fine with cloud” |
| DIY pain | Ops/security unhappy | Happy with status quo |
| Boundary | Air-gap or strict egress | Private SaaS enough |
| Owner clear | Named team | “Nobody would own hardware” |
| PoC criteria | Concrete | Vague interest only |
