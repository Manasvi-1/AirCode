# PoC operations runbook (software)

## Day 0 — Prep
1. Confirm Eng + Security champions.  
2. Agree success criteria from PoC one-pager.  
3. Choose host: customer GPU cage **or** founder AC-PoC loaner.

## Day 1 — Install
```bash
bash scripts/install-dev.sh
# Real models on founder/dev_tether GPU host only:
#   ollama pull qwen2.5-coder:14b && ollama pull nomic-embed-text
#   # or: AIRCODE_DEV_TETHER=1 bash scripts/fetch-model-pack.sh
#   AIRCODE_DEMO_MOCK=0 bash scripts/run-gateway.sh
# Customer air-gap: apply signed USB pack (docs/operations/model-packs.md) — never ollama pull
# Mock narrative:
bash scripts/demo.sh
bash scripts/install-desk-config.sh
```

## Day 2 — Security walkthrough
- Walk questionnaire v2  
- Show `PHONE_HOME=0`, audit export, unsigned update refusal  
- Fill air-gap proof notes if NIC can be dropped  

## Days 3–10 — Usage
- Index agreed internal-tools/docs repos only  
- Daily check-in; friction log in `docs/operations/` (customer-owned notes)

## Closeout
- Readout: metrics export, open findings, go/no-go for pilot  
- LOI outline → counsel  
