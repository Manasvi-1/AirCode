# OpenAI-compatible surface (v0.1)

Gateway exposes:

| Method | Path | Notes |
|---|---|---|
| GET | `/health` | No auth |
| GET | `/v1/models` | Bearer |
| POST | `/v1/chat/completions` | Bearer; stream=false in v0.1 |
| POST | `/v1/embeddings` | Bearer; hash fallback if Ollama down |
| POST | `/v1/rag/index` | Bearer; `{documents:[{path,text}]}` |
| POST | `/v1/rag/search` | Bearer; `{query, top_k}` |
| GET | `/admin/audit/export` | Bearer |
| GET | `/admin/phone-home` | Bearer |

Auth: `Authorization: Bearer <AIRCODE_API_TOKEN>`
