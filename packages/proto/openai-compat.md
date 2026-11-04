# OpenAI-compatible surface (v0.1)

Gateway exposes:

| Method | Path | Notes |
|---|---|---|
| GET | `/health` | No auth |
| GET | `/v1/models` | Bearer |
| POST | `/v1/chat/completions` | Bearer; stream=false in v0.1 |
| POST | `/v1/embeddings` | Bearer; hash fallback if Ollama down |
| POST | `/v1/rag/index` | Bearer; `{documents:[{path,text}]}` |
| POST | `/v1/rag/index-path` | Bearer; `{path}` under `AIRCODE_INDEX_ALLOW_ROOTS` |
| POST | `/v1/rag/search` | Bearer; `{query, top_k}` |
| POST | `/v1/agent/apply` | Bearer; `{path, content, confirm:true}` allowlisted writes only |
| GET | `/admin/audit/export` | Bearer |
| GET | `/admin/phone-home` | Bearer |
| GET | `/admin/status` | Bearer |
| GET | `/admin/network` | Bearer |
| GET | `/admin/models` | Bearer |
| GET/POST | `/admin/seats` | Bearer |
| POST | `/admin/seats/{id}/deactivate` | Bearer |

Chat supports `stream: true` (SSE via Ollama).

Auth: `Authorization: Bearer <AIRCODE_API_TOKEN>`
