# AirCode Architecture (v1.0)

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
  ├── audit JSONL           → metadata by default
  ├── rate limit + security headers
  └── never-phone-home      → denylist + airgap mode
        │
        ├── Ollama (LLM + embed)  [or mock]
        └── LanceDB

AirCode Admin (static) → /admin/* status, seats, metrics, audit
Host target: Ubuntu 24.04 · LUKS · UFW · PHONE_HOME=0
(v1.0 ships software stack; full image bake deferred — see DECISIONS-v1.md)
```

See `threat-model.md` and venture plan for trust boundaries.
