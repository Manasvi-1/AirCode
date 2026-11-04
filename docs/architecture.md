# AirCode Architecture (v0.1)

```
AirCode Desk (Code - OSS + Continue)
        │  LAN · Bearer token
        ▼
AirCode Gateway (FastAPI)
  ├── /v1/chat/completions  → Ollama (local)
  ├── /v1/embeddings        → Ollama (hash fallback)
  ├── /v1/rag/*             → LanceDB
  ├── audit JSONL           → metadata by default
  └── never-phone-home      → denylist + airgap mode
        │
        ├── Ollama (LLM + embed)
        └── LanceDB (encrypted volume in prod)

AirCode Admin (static stub) → gateway admin routes
Host: Ubuntu 24.04 · LUKS · UFW · PHONE_HOME=0
```

See venture plan and `threat-model.md` for trust boundaries.
