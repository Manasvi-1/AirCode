# AirCode — Demo Video Script (~5–7 min, unlisted)

**Purpose:** Send to design partners / funders. Record on founder machine.  
**Default path:** `AIRCODE_DEMO_MOCK=1` if no GPU; note on-screen “mock mode — real Ollama on PoC unit.”

## Shot list

| # | Time | Visual | Voiceover |
|---|---|---|---|
| 1 | 0:00–0:30 | Title card: AirCode · never phones home | One-liner + who it’s for (regulated teams banned from cloud agents). |
| 2 | 0:30–1:00 | Terminal: `ip route` / unplug callout | “Inference stays on the box. Air-gap by default.” |
| 3 | 1:00–1:40 | `bash scripts/demo.sh` or health JSON | Show `phone_home: 0`, `network_mode: airgap`. |
| 4 | 1:40–3:00 | RAG chat answer with file cites | Index `fixtures/sample-repo`, ask auth + training policy. |
| 5 | 3:00–3:40 | Agent apply confirm=false then true | Human-in-the-loop writes. |
| 6 | 3:40–4:20 | Admin: audit export + metrics + policy | Metadata audit; no prompt dump by default. |
| 7 | 4:20–5:00 | Update dry-run / PHONE_HOME overlay | Signed offline updates; unsigned refused. |
| 8 | 5:00–5:30 | Close card + contact | PoC ask; no certification theater. |

## B-roll optional
Desk Continue completions against gateway; nftables dry-run output.

## Do not film
Customer source, secrets, real partner names without permission.
