# AirCode Desk Web (minimal)

Browser Desk for air-gapped demos: connect to Gateway, index an allowlisted path, RAG chat with citations, and run the phone-home probe.

## Offline / air-gap

- **No required CDN.** Core UX uses system fonts only (`index.html`).
- Talks only to the Gateway base URL you enter (default `http://127.0.0.1:8080`).
- Bearer token must match `AIRCODE_API_TOKEN`.

## Serve locally

```bash
# From repo root — static file server on :8091
python3 -m http.server 8091 --directory apps/desk-web --bind 127.0.0.1

# Or via compose (desk-web service)
docker compose up -d desk-web
# → http://127.0.0.1:8091
```

Open the page, set Gateway + token, click **Connect**, then **Index repo** / **Ask** / **Phone-home probe**.

## Related Gateway endpoints

| Path | Auth | Role |
|---|---|---|
| `GET /health` · `GET /health/deep` | no | Status / demo deep health |
| `POST /v1/rag/index-path` · `/v1/rag/chat` | Bearer | Index + ask-the-codebase (`citations`) |
| `GET /admin/security/phone-home-probe` | Bearer | Denylist refuse proof |
| `GET /admin/readiness` | Bearer | Software PoC gate |

Companion IDE Desk config remains under [`apps/desk`](../desk) (Continue, telemetry off).
