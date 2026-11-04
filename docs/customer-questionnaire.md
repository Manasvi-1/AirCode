# Customer security questionnaire pack (outline)

Bootstrap answers for design partners (expand per CAIQ-lite later):

1. **Data residency:** Inference and indexes stay on customer-controlled appliance; no cloud control plane.
2. **Egress:** Air-gap mode has no default route; `PHONE_HOME=0`; CI asserts denylist.
3. **Encryption:** LUKS at rest; TLS on LAN optional/mTLS phase-2.
4. **Auth:** Local seats + API tokens (v1); OIDC optional later.
5. **Audit:** JSONL metadata (prompts off by default); export via Admin.
6. **Updates:** Signed offline media only; unsigned refused.
7. **Training:** No customer code/prompts used for training; no training pipeline in product.
8. **Certifications:** Designed for regulated environments — **not** SOC2/ISO/HIPAA certified until audited.
