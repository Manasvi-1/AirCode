# OpenAI-compatible surface (v0.1)

Gateway exposes:

| Method | Path | Notes |
|---|---|---|
| GET | `/health` | No auth |
| GET | `/health/deep` | No auth — demo deep health (no secrets) |
| GET | `/v1/models` | Bearer |
| POST | `/v1/chat/completions` | Bearer; stream=false in v0.1 |
| POST | `/v1/embeddings` | Bearer; hash fallback if Ollama down |
| POST | `/v1/rag/index` | Bearer; `{documents:[{path,text}]}` |
| POST | `/v1/rag/index-path` | Bearer; `{path}` under `AIRCODE_INDEX_ALLOW_ROOTS` |
| POST | `/v1/rag/search` | Bearer; `{query, top_k}` |
| POST | `/v1/rag/chat` | Bearer; retrieve + chat (`{query, top_k, model}`); response includes `citations` |
| POST | `/v1/agent/apply` | Bearer; `{path, content, confirm:true}` allowlisted writes only |
| GET | `/admin/audit/export` | Bearer |
| GET | `/admin/phone-home` | Bearer |
| GET | `/admin/security/phone-home-probe` | Bearer; denylist refuse proof (`all_blocked`) |
| GET | `/admin/status` | Bearer |
| GET | `/admin/metrics` | Bearer |
| GET | `/admin/readiness` | Bearer — software PoC/funder gate |
| GET | `/admin/policy` | Bearer |
| GET | `/admin/network` | Bearer |
| GET | `/admin/models` | Bearer |
| GET/POST | `/admin/seats` | Bearer |
| POST | `/admin/seats/{id}/deactivate` | Bearer |

Chat supports `stream: true`. Set `AIRCODE_DEMO_MOCK=1` for GPU-free mock responses.

Auth: `Authorization: Bearer <AIRCODE_API_TOKEN>`
