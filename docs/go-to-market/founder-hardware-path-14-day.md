# Next 14 days — founder hardware path (post v2.0.0)

**Audience:** Founder executing after software PoC is tagged and on GitHub.  
**Does not require:** lawyer, Packer ISO ceremony, or production cosign root (those stay parked).  
**Does require:** your time, existing machine inventory, and discovery conversations.  
**Companion:** store runbook `/cursor/stores/self/docs/aircode-14-day-bootstrap.md` (day-by-day commands). This sheet is the **compressed execution checklist** for the metal-gated path.

**Defaults:** Ubuntu 24.04 · Ollama · Code - OSS + Continue · RTX 4060 Ti **16GB** class · no custom silicon · no Jetson for coding.

---

## Status entering this window

| Item | State |
|---|---|
| Software monorepo | **v2.0.0** on `main` (`Manasvi-1/AirCode`) |
| GPU-free demo / readiness | `scripts/demo.sh`, `scripts/check-readiness.py` |
| GTM pack | Pitch, LOI outline, discovery script, ICP CSV, video script |
| Still blocked | Real 14B quality (needs metal) · counsel-reviewed LOI · entity |

---

## Hard gates (do not skip)

1. **No GPU purchase** until ≥2 discovery conversations confirm real no-egress / cloud-agent ban.
2. **No certification claims** (SOC 2 / HIPAA / ISO) — say “designed for air-gapped environments.”
3. **No counsel-skipping:** LOI outline stays draft until a lawyer reviews before send.
4. **One SKU only** if buying: AC-Dev / AC-PoC class (4060 Ti 16GB, 64GB RAM, 2TB NVMe).

---

## Day-by-day checklist

### Day 1 — ICP + inventory
- [ ] Copy `icp-30-orgs.csv`; follow `icp-fill-guide.md`
- [ ] Fill / verify 30 rows; ≥5 warm intros marked
- [ ] Run hardware inventory (`nvidia-smi`, RAM, disk) on candidate box
- [ ] Write decision: **keep existing** / **wait** / **buy-only-after-Day-10**

### Day 2–3 — Local inference path (if machine exists)
- [ ] Ubuntu 24.04 + NVIDIA drivers **or** document “CPU-only Desk client until metal”
- [ ] Ollama up; pull one code model + embed model **only if VRAM allows**
- [ ] If &lt;12GB VRAM: skip model pull; use GPU-free `scripts/demo.sh` for narrative demos

### Day 4 — Air-gap proof
- [ ] Unplug / no default route; re-run demo or Desk chat
- [ ] Fill `docs/security/air-gap-proof-notes.md` (commands + screenshot paths)

### Day 5–6 — Trust artifacts already in repo
- [ ] Skim `docs/threat-model.md` + `docs/never-phone-home.md` — note gaps for metal later
- [ ] Confirm GitHub: secret scanning on; `SECURITY.md` present (baseline doc in store)

### Day 7–8 — Desk + RAG on real or fixture repo
- [ ] Point Desk/Continue at local OpenAI-compatible endpoint **or** run gateway from repo
- [ ] Index `fixtures/sample-repo` (or one internal tools repo); one cited answer

### Day 9 — Admin sketches only
- [ ] Paper/Figma: seats, model pack+sig, network mode, audit export, USB update
- [ ] **No** new Admin UI build this window

### Day 10 — Discovery (five questions only)
- [ ] Send ≥5 invites from ICP warm list (`discovery-call-script.md`)
- [ ] Log answers in `~/aircode-bootstrap/discovery-log.md`
- [ ] Count confirmed air-gap / ban pains — need **≥2** to unlock Day 11 buy

### Day 11 — Hardware buy gate
- [ ] If gates fail → write **no-buy** note; keep software demos + more discovery
- [ ] If gates pass **and** VRAM &lt;12GB → one BOM quote (₹1.0–1.8L), save `bom-ac-dev.md`
- [ ] Forbidden: Jetson-for-coding, dual-GPU vanity, custom silicon

### Day 12–13 — Sales artifacts (still no lawyer send)
- [ ] Customize `poc-one-pager.md` blanks for your name/entity TBD
- [ ] Customize `loi-outline.md`; mark every `[COUNSEL]` — **do not send**
- [ ] Record or dry-run `demo-video-script.md` (unlisted only if you choose)

### Day 14 — Outreach + go/no-go
- [ ] Send demo / pitch to **2** design-partner candidates with confirmed pain
- [ ] Ask for cage/on-site PoC slot next month — not multi-year quote
- [ ] Calendar: Day-30 go/no-go per venture plan kill criteria

---

## Spend caps

| Path | Cap |
|---|---|
| Machine already ≥12–16GB VRAM | ₹0–15k incidentals |
| Buy AC-Dev after gates | ₹1.0–1.8L once |
| Lawyer / entity | **Out of this checklist** — schedule after LOI interest |

---

## Exit checklist (end of 14 days)

- [ ] ICP list usable (≥30 rows, ≥5 warms)
- [ ] Hardware keep/wait/buy decision written
- [ ] Air-gap proof notes filled **or** explicitly blocked on metal with demo.sh fallback
- [ ] ≥5 discovery invites; aim ≥3 completed
- [ ] Buy or no-buy documented
- [ ] Admin sketches only
- [ ] PoC + LOI drafts ready for counsel later
- [ ] 2 partner outreaches sent **or** scheduled

**Next after exit:** venture plan Days 1–30 appliance hardening on real metal (LUKS, nftables, image bake) — still no custom silicon.
