# AirCode — Low-Cost Strength Playbook

**Audience:** Manasvi (continuous improvement + lean BOM)  
**Product:** AirCode — air-gapped coding & docs AI appliance  
**Research stamp:** 2026-11-05 ~01:40 Asia/Calcutta (IST)  
**FX assumption:** ≈ ₹83 ≈ $1 (same as venture plan; recheck when quoting)  
**Companions:** [`aircode-improvement/bom-comparison.csv`](aircode-improvement/bom-comparison.csv) · [`aircode-improvement/model-tier-matrix.md`](aircode-improvement/model-tier-matrix.md)  
**Sources / uncertainty:** Project-store `internal/aircode-research-low-cost-strength.md` (not in this git repo)  
**Not legal / customs / certification advice.** No SOC 2 / ISO / HIPAA claims.

---

## How to use this weekly (5–20 min)

| Cadence | Do this | Decision rule |
|---|---|---|
| **Weekly** | Skim GPU street prices (India: MD / Vedant / Computify / OLX; note used vs new). Re-check Ollama tags for primary code + embed packs. Glance Tabnine / Codeium air-gap pages. | Buy only after discovery gates; never chase a “deal” that breaks CUDA/Ollama path. |
| **Monthly** | Re-read license rows for packs you ship (Qwen / Nomic / any new candidate). Refresh BOM CSV ranges. Re-run questionnaire gap list vs latest partner asks. | Update pack manifests + `LICENSE-NOTES.txt` before any USB redistributes weights. |
| **Before each PoC unit** | Lock BOM path (India retail vs China import). Run thermal + egress proof. Sign model pack. | If BFSI buyer: prefer India-invoice NVIDIA + documented supply chain over cheapest grey import. |

**Sacred constraints (do not “optimize” away):** `PHONE_HOME=0` on customer images · no `curl\|bash` on cage units · no fake certifications · weights never in git · customer air-gap never `ollama pull`.

---

## 1. Executive levers

### Top 5 cost levers
1. **Buy after discovery gates** — ≥2 real air-gap/ban conversations before any GPU (venture plan / 14-day path). Saves ₹1–1.8L if thesis soft.
2. **Used/refurb 4060 Ti 16GB in India** — street ~₹33–40k vs new list ~₹44–48k (often OOS); biggest single BOM cut without leaving CUDA.
3. **One SKU only (AC-Dev = AC-PoC)** — no Jetson-for-coding, no dual-GPU vanity, no custom chassis in bootstrap.
4. **Customer-supplied weights mode** — avoid legal + USB redistribution cost until counsel clears commercial pack; founder still ships signed empty/manifest path.
5. **Software-first PoC** — GPU-free `demo.sh` + desk-web for narrative; spend metal only when a cage slot is real.

### Top 5 strength upgrades (PoC conversion, not overbuild)
1. **Signed offline model pack apply in Admin** — verify → install → show sig status (trust theater that wins security).
2. **Air-gap proof one-pager filled on that unit** — `ip route`, nftables deny, packet capture snippet; attach to questionnaire.
3. **Desk “time-to-first-completion” polish** — Continue/desk config pin to LAN only; telemetry off; one scripted bugfix + docs Q&A.
4. **Audit export + readiness** — already in v2.1.x; make it the first Admin screen partners see.
5. **RBAC kill switches that CISOs ask for** — terminal tools off by default; confirm-before-write; repo allowlist.

---

## 2. Hardware / BOM

### Decision: default SKU remains RTX 4060 Ti **16GB** class

| Path | When | Target all-in (1 unit) | Notes |
|---|---|---|---|
| **A — India retail/refurb (preferred for BFSI trust)** | First PoC after gates | ₹1.0–1.6L ($1,200–1,900) | Invoice + warranty story; used GPU OK if tested |
| **B — China grey / Taobao + courier** | Only founder AC-Dev if A unavailable | Sticker save possible; **landed often ≥ A** after duty/freight/risk | Trust + warranty + delay kill BFSI narrative |
| **C — Newer 16GB CUDA (e.g. RTX 5060 Ti 16GB)** | If 4060 Ti OOS and price ≤ ~₹55–70k | Similar BOM band | Prefer **16GB** SKU; avoid 8GB “5060 Ti” trap |
| **D — Jetson Orin Nano Super** | Demo/docs-only AC-Lite | ~₹35k kit class | **Not** coding-agent primary |

### Cheapest viable AC-Dev / AC-PoC (parts intent)

| Part | Spec target | Lean India band (INR) | Do not |
|---|---|---|---|
| GPU | RTX **4060 Ti 16GB** (Zotac Twin Edge / MSI Ventus class) | New list ~44–48k (often OOS); used ~33–40k | 8GB cards; mining-unknown without stress test |
| CPU | Ryzen 5 / i5 class (6–8c) non-F if iGPU useful for install | 12–20k | Threadripper / HEDT for PoC |
| MB | B650 / B760 **Mini-ITX or mATX** with ≥1× PCIe x16, 2× M.2 | 10–18k | Wi-Fi-only NUCs with soldered 8GB laptop GPU |
| RAM | **64GB** DDR4/DDR5 (2×32) | 12–20k | 16GB “save money” — RAG + OS + model suffer |
| NVMe | **2TB** Gen3/4 (OS + models + index) | 8–14k | Tiny 256GB + external spinning rust as primary |
| PSU | **650W+** reputable 80+ Gold, GPU 8-pin ready | 6–10k | No-name 450W for “efficiency” |
| Case | Compact tower or known Mini-ITX with GPU clearance + intake | 4–8k | Sealed “appliance look” with no airflow |
| **Unit total** | | **₹0.9–1.6L** typical | Jetson clusters, Apple-only, Arc-primary |

Full line items: [`aircode-improvement/bom-comparison.csv`](aircode-improvement/bom-comparison.csv).

### China import — when it saves vs when it kills trust

| Saves | Kills trust / money |
|---|---|
| Founder lab spare parts when India OOS | BFSI “where did this GPU come from?” with no invoice |
| Commodity RAM/NVMe with GSTIN ITC path (entity) | Personal courier grey import billed as gift (higher duty, customs risk) |
| — | Fake “NVIDIA” / used-as-new, thermal paste dry, BIOS locks |
| — | Weeks in customs; valuation disputes on below-market invoices |

**India customs / GST notes (planning bands — verify with broker/CA):**

| Route | Planning duty mental model | Source class |
|---|---|---|
| **Personal import** (courier/post, monetary, CTH 9804) | Often cited **~30.98% of CIF** (10% BCD + SWS on BCD + 18% IGST on CIF+BCD+SWS) | Mumbai / Bengaluru Customs FAQs (2025) |
| **B2B / GST-registered** IT equipment | Often **~18% IGST on CIF** if BCD 0% under ITA-1 classification — **ITC may offset** if eligible | Trade guides (classification disputes common) |
| Exemption | Personal CIF ≤ ₹1,000 → often duty-exempt (irrelevant for GPUs) | Customs notifications |

**Freight / practical risk:** GPU alone from CN → IN: expect freight + insurance + possible COD duty; opened boxes; RMA nearly impossible. Prefer **India seller with GST invoice** for anything that leaves the building with a customer.

### Alternatives — secondary only

| Option | Verdict for AirCode |
|---|---|
| **Intel Arc (A770 16GB / B580 12GB)** | Cheap VRAM story; Ollama Arc path is second-class (SYCL/IPEX/Vulkan friction). **Not primary SKU.** |
| **AMD Radeon (ROCm list)** | Ollama documents ROCm for named cards; still more driver/support risk than CUDA for solo founder + India BFSI familiarity. Secondary. |
| **Apple Silicon** | Fine for founder Desk demos (MLX/Metal); **not** the Ubuntu appliance image target. |
| **Jetson Orin Nano Super (~8GB)** | AC-Lite demos / booth; **forbid** as coding PoC metal. |

### Thermals / power (India cage / desk)

- 4060 Ti class TDP ~160W; plan **system draw ~250–350W** peak under load; UPS for PoC cages if power flaps.
- Ambient: document max **~32–35°C** room; leave 5–10 cm intake; refuse sealed AV racks without airflow.
- Stress before ship: `nvidia-smi` dmon + 15 min generation load; abort if throttling to unusable tokens/s.

### What NOT to buy (bootstrap)

- Custom silicon / FPGA / ASIC talk hardware  
- Jetson **clusters** for coding agents  
- Dual 4090 “lab flex” before LOI  
- Apple Mac Studio as the **customer** appliance  
- Fancy injection-molded chassis  
- 8GB “almost 16GB” SKUs for the primary coding pack  
- Unsigned grey BIOS mods / miner farms without burn-in  

---

## 3. Models

### Tier matrix (code + embed)

See [`aircode-improvement/model-tier-matrix.md`](aircode-improvement/model-tier-matrix.md) for full table. Summary:

| VRAM | Code default (Ollama-ish) | Quant posture | Embed |
|---|---|---|---|
| **8GB** | `qwen2.5-coder:7b` (or 3B for smoke) | Q4 default OK | `nomic-embed-text` |
| **12GB** | `qwen2.5-coder:14b` Q4_K_M (~12GB) — tight | Prefer Q4; short context | nomic / `bge-m3` if multilingual |
| **16GB (SKU default)** | `qwen2.5-coder:14b` Q5_K_M or Q4 with headroom | **Q5 sweet spot** for PoC honesty | nomic (Apache-2.0 — verify tag) |
| **24GB** | `qwen2.5-coder:32b` Q4 **or** `qwen3-coder:30b` MoE Q4 | Q4 dense 32B is tight; MoE often nicer latency | same |

**Bootstrap lock (unchanged unless eval wins):** 14B coder + nomic-embed on 16GB — sell “air-gapped 14B–32B class,” not frontier parity.

### Quant tradeoffs

| Quant | Quality | VRAM / speed | Use |
|---|---|---|---|
| Q3 / IQ | Risky for agent edits | Fits small cards | Avoid for demos |
| **Q4_K_M** | Good default | Best fit curve | 12GB / 32B-on-24GB |
| **Q5_K_M** | Noticeably better for code | Needs 16GB for 14B comfort | **AC-PoC default** |
| Q8 | Marginal gains for cost | Often needs 24GB for 14B | AC-Pro experiments |
| FP16 | Reference | Not PoC | Eval only |

### Licenses — redistribution vs customer-supplied

| Family | License signal (re-verify before ship) | Appliance USB with weights? |
|---|---|---|
| **Qwen2.5-Coder** (0.5/1.5/7/14/32B) | Apache-2.0 on checked checkpoints (openweightlicenses / Ollama blobs; **3B may be research-restricted**) | Likely OK with attribution — **counsel + LICENSE-NOTES.txt** |
| **Qwen3-Coder** (30B-A3B, etc.) | Apache-2.0 on Ollama license blob (2026) | Same — verify exact tag |
| **nomic-embed-text** | Apache-2.0 | Likely OK with notices |
| **BGE-M3** | MIT (upstream card) | Likely OK |
| **DeepSeek-Coder-V2** | Custom DeepSeek license + use-based restrictions | Prefer **customer-supplied** or counsel first |
| **Codestral** | MNPL / non-production class | **Do not** ship in commercial appliance |
| **Llama / CodeLlama** | Meta community / restricted redistribution patterns | Customer-supplied only unless counsel clears |

**Policy:** If unsure → customer pulls on *their* tethered staging host under *their* acceptance → AirCode verifies + air-gaps. Product still never phones home.

### Push / load without phoning home

| Audience | Method | Forbidden |
|---|---|---|
| Founder `dev_tether` | `ollama pull` / `AIRCODE_DEV_TETHER=1 scripts/fetch-model-pack.sh` | Shipping tether scripts on customer image |
| Customer air-gap | USB pack: `manifest.json` + `checksums.sha256` + `pack.sig` + `weights/*.gguf` → `verify-model-pack.py --require-sig` → local install | `ollama pull`, HF curl, registry.ollama.ai |
| CI | Tiny fixtures only | Real weight downloads |

Keep following [`../operations/model-packs.md`](../operations/model-packs.md).

---

## 4. Software / integration — what to build next

### Already strong enough for narrative PoC (v2.1.1)
Gateway (chat/RAG/audit/agent apply) · Admin stubs · desk-web · phone-home probe · model-pack verify · release tarball · readiness · GTM/security packs.

### Build next (conversion order — stop when partner unblocks)

| Priority | Item | Why | Avoid |
|---|---|---|---|
| P0 | **Real metal bake:** Ubuntu 24.04 + NVIDIA + Ollama + LUKS + nftables on AC-Dev | Demo credibility | Packer perfectionism |
| P0 | **USB model pack end-to-end** on one unit | Security review closer | Multi-pack marketplace |
| P1 | Admin: model pack status + “apply from media” UX | CISO moment | Pretty charts |
| P1 | Desk Continuum: one golden `config.json` + offline VSIX path | Engineer moment | JetBrains parity |
| P2 | Cosign root on YubiKey + documented ceremony | Funder/partner trust | Keyless cloud signing as brand story |
| P2 | OIDC to customer IdP | Enterprise checkbox | Building IdP |
| P3 | vLLM when ≥4 concurrent interactive users | Latency under load | Premature k8s |
| Later | Fleet SaaS, fine-tune UI, multi-site | — | Year-1 traps |

**Overbuild watchlist:** custom IDE fork, multi-tenant control plane, training studio, SOC2 project before LOI, Apple-first stack.

---

## 5. Security — air-gap on a budget

### Minimum ship bar (customer unit)

- [ ] LUKS full disk; unlock story documented (passphrase / TPM if present — honest about measured-boot limits)
- [ ] UFW/nftables default-deny; only Gateway + Admin (+ SSH if customer demands, key-only, non-default port)
- [ ] `PHONE_HOME=0`; no apt auto-network to public mirrors on cage image
- [ ] Signed updates + signed model packs; unsigned refused
- [ ] SBOM (Syft) per software release; gitleaks clean
- [ ] Audit metadata default; full prompts opt-in
- [ ] Desk telemetry off; marketplace disabled

### Questionnaire gaps to close before BFSI deep review

| Gap | Cheap close |
|---|---|
| Hardware provenance / BOM attestation | India GST invoice PDF + serials appendix |
| Secure Boot / measured boot | Enable where possible; document “best effort, not attestation product” |
| mTLS Desk→Gateway | Ship optional certs (`gen-dev-certs`); default token OK for early PoC |
| Vulnerability SLA | Written “USB advisory within X days of critical” — no fake cert |
| Pentest | Offer partner-led or ₹-bounded external after paid pilot — not day-0 |
| Supply chain (cheap GPU) | Burn-in log + hash of image; refuse mysterious BIOS tools |
| Subprocessors list | Explicit “none for inference”; list OSS run locally |

### Threats cheap hardware introduces

| Threat | Mitigation |
|---|---|
| Counterfeit / backdoored NIC/GPU firmware | Buy known sellers; disable unused radios; prefer Ethernet-only appliance mode |
| Stolen / cloned disks | LUKS always; never ship passphrase in clear with unit |
| “Refurb” that fails mid-PoC | 24–48h soak test; spare NVMe |
| Grey import with no RMA | Keep founder spare; don’t strand partner on one card |
| Preinstalled Windows malware on used towers | **Wipe + Ubuntu from known ISO**; never “reuse seller OS” |

---

## 6. Cost stack (1–3 units + lean burn)

### Hardware CapEx bands (India-assembled CUDA path)

| Qty | Lean (used GPU) | Standard (new/OOS hunt) | USD (~₹83) |
|---|---|---|---|
| 1 AC-Dev | ₹0.9–1.3L | ₹1.1–1.6L | $1,100–1,900 |
| 2 (Dev+PoC) | ₹1.8–2.6L | ₹2.2–3.2L | $2,200–3,850 |
| 3 | ₹2.7–3.9L | ₹3.3–4.8L | $3,250–5,800 |

Add: YubiKey ₹5–8k · USB media/labels ₹5k · legal buffer ₹50k–1L (do not skip).

### Monthly lean opex (ex founder salary)

| Item | INR / mo | USD / mo |
|---|---|---|
| Domain/email/GitHub | 0.5–3k | $6–35 |
| Object storage / occasional cloud GPU eval | 0–10k | $0–120 |
| Travel/SIM/incidentals | 2–15k | $25–180 |
| **Lean total** | **₹5–25k** typical · stretch ₹40–80k with travel | **$60–300** · stretch $500–950 |

Aligns with venture plan: **₹3.5–6.5L / 3–6 months** bootstrap headline for 2-unit path.

### China sourcing scorecard for BFSI

| Buyer signal | Prefer |
|---|---|
| “Show invoice / OEM warranty” | India authorized / GST path |
| “Cage next month, lowest CapEx” | India used 4060 Ti 16GB with test video |
| “We supply the GPU” | Software image + pack only — **best trust** |
| “Import from your CN ODMs” | Defer until entity + broker + pilot revenue |

---

## 7. Go-to-market ops (cheap strength)

1. **Discovery before BOM** — script already in kit; log air-gap proof points.  
2. **Paid PoC fee ₹1–2L or LOI** before second unit.  
3. **One vertical message** (India BFSI / healthcare IT) for 90 days.  
4. **Demo script:** unplug → Desk cite → apply → Admin audit → update/model sig.  
5. **Funder story:** capital efficiency + LOIs — not silicon. Checklist: repo `docs/go-to-market/funder-readiness-checklist.md` + this playbook’s weekly cadence.

---

## 8. Ongoing research checklist

### Weekly
- [ ] 4060 Ti 16GB / 5060 Ti **16GB** India street (new + used)  
- [ ] Primary Ollama tags still resolve; note breaking renames  
- [ ] One competitor air-gap claim (Tabnine / Codeium / Cody / Tabby)  
- [ ] Any partner questionnaire new question → add to security pack backlog  

### Monthly
- [ ] License re-check for shipped packs (Qwen / Nomic / candidates)  
- [ ] Refresh [`bom-comparison.csv`](aircode-improvement/bom-comparison.csv) price bands + date  
- [ ] Eval: does `qwen3-coder:30b` beat 14B Q5 on your harness on 16–24GB?  
- [ ] Dependabot/gitleaks hygiene on build machine  
- [ ] Customs/GST planning note if entity status changed  

### Kill / pivot triggers (from venture plan)
- Day 30: cannot run usable coding loop on metal → pause hardware bets  
- Day 90: no LOI/paid PoC/strong commit → revisit appliance vs software-on-customer-GPU  

---

## 9. Quick reference links

| Doc | Path |
|---|---|
| Venture plan | Project-store `docs/offline-enterprise-ai-appliance-plan.md` (not in this git repo) |
| 14-day bootstrap | [`../go-to-market/founder-hardware-path-14-day.md`](../go-to-market/founder-hardware-path-14-day.md) + Project-store bootstrap runbook |
| Kit | Project-store `docs/aircode-kit/` (templates also mirrored under `docs/` here) |
| Model packs runbook | [`../operations/model-packs.md`](../operations/model-packs.md) |
| Never phone home | [`../never-phone-home.md`](../never-phone-home.md) |
| Research sources | Project-store `internal/aircode-research-low-cost-strength.md` (not in this git repo) |

---

*Playbook is living: update bands with dates; do not invent certifications; counsel before commercial weight redistribution or import structuring.*
