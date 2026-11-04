# AirCode Architecture (v2.0)

```
AirCode Desk (Code - OSS + Continue)
        │  LAN · Bearer token
        ▼
AirCode Gateway (FastAPI)  ·  AIRCODE_DEMO_MOCK optional
  ├── /v1/chat/completions  → Ollama or mock
  ├── /v1/embeddings        → Ollama / hash / mock
  ├── /v1/rag/index|search  → LanceDB
  ├── /v1/rag/chat          → retrieve + chat (ask codebase)
  ├── /v1/agent/apply       → confirm-before-write allowlist
  ├── /admin/readiness      → software PoC readiness gate
  ├── audit JSONL           → metadata by default
  ├── rate limit + security headers
  └── never-phone-home      → denylist + airgap mode
        │
        ├── Ollama (LLM + embed)  [or mock]
        └── LanceDB

AirCode Admin (static) → /admin/* status, seats, metrics, audit
Host target: Ubuntu 24.04 · LUKS · UFW · PHONE_HOME=0
Software PoC + funder pack ships in-repo; full ISO Packer bake and production
cosign root remain founder metal/ceremony — see DECISIONS-v2.md.
```

Trust boundaries: [threat-model.md](threat-model.md) · Sacred rule: [never-phone-home.md](never-phone-home.md)
