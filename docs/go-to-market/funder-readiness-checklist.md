# Funder readiness checklist — AirCode v2.0

Mark when true. Software items are gated by `scripts/check-readiness.py`.

## Product proof
- [x] Offline demo script (`scripts/demo.sh`) GPU-free
- [x] RAG ask-the-codebase + audit + never-phone-home assertions
- [x] Signed update verify path + egress/harden scripts
- [ ] Live demo on ≥16GB VRAM AC-Dev with real 14B model (hardware)
- [ ] Recorded unlisted air-gap video uploaded (founder action)

## Traction narrative
- [x] ICP list template (30 orgs CSV)
- [x] Discovery call script
- [x] PoC one-pager + LOI outline (counsel before send)
- [ ] ≥2 design-partner conversations logged
- [ ] ≥1 LOI or paid PoC

## Trust
- [x] Threat model + never-phone-home + SECURITY.md
- [x] Customer questionnaire pack v2
- [x] Incident response + data handling outlines
- [ ] Counsel review of LOI / PoC agreement
- [ ] Incorporation + IP assignment

## Capital story
- [x] BOM ranges in venture plan (store docs)
- [x] Explicit “no custom silicon in year 1”
- [x] Low-cost strength playbook + BOM/model matrices (Project store: `docs/aircode-low-cost-strength-playbook.md`, `docs/aircode-improvement/`) — refresh price bands monthly
- [ ] Bank/runway numbers founder-owned (private)

## Distribution
- [x] Local monorepo tagged release
- [x] Private GitHub `Manasvi-1/AirCode` — `main` + tag `v2.0.0` @ `a8cb566`
