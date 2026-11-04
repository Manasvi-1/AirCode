# ICP fill guide — 30 beachhead orgs

**Purpose:** Turn `icp-30-orgs.csv` from EXAMPLE stubs into a real outreach list.  
**Owner:** Founder (Manasvi). No lawyer or GPU required for this step.  
**ICP lock:** India BFSI / healthcare IT / legal-tech / captive regulated product orgs, ~50–500 engineers, cloud coding agents banned or heavily restricted.

---

## Rules

1. Keep every fictional or unconfirmed row marked `EXAMPLE` in `example_flag` until you personally verify the org and a contact path.
2. Do **not** cold-email EXAMPLE domains or invent employee names as if real.
3. Prefer **warm intros** over spray LinkedIn. A weak warm path beats a polished cold pitch.
4. Beachhead wedge for first talks: **internal tools + docs** repos, not core banking/PHI product code.
5. Stop and revisit ICP if after 10 conversations fewer than 2 confirm a real no-egress / cloud-agent ban.

---

## Column cheat sheet

| Column | What “good” looks like |
|---|---|
| `org_name` | Legal / trading name you can say aloud |
| `vertical` | BFSI / fintech / healthcare IT / legal-tech / insurance captive / other regulated |
| `hq_city` | India city for travel/cage realism |
| `approx_eng_size` | Integer guess; 50–500 preferred |
| `persona_champion` | Eng / Platform / DevEx title |
| `persona_economic_buyer` | Usually CISO or VP Security (+ CTO) |
| `warm_intro` | Named path (“college batchmate → DevEx”) or `none — LinkedIn` |
| `banned_cloud_agents` | `yes` / `no` / `unknown` — update after discovery |
| `diy_today` | What they do instead (Ollama, shadow ChatGPT, nothing, Tabnine…) |
| `next_step` | Concrete action this week |
| `notes` | Wedge, cage constraints, politics |
| `example_flag` | `EXAMPLE` until verified; then blank or `VERIFIED` |

---

## Fill workflow (≈90 min Day 1)

1. Duplicate the CSV → `~/aircode-bootstrap/icp-30-orgs.csv` (keep repo template clean if you prefer).
2. Replace EXAMPLE org names with real targets you recognize from work, alumni, accelerators, or public “Copilot banned” chatter.
3. Mark ≥5 rows with a real warm-intro path.
4. Schedule Day 10 discovery from the warmest 8–10 rows (script: `discovery-call-script.md`).
5. After each call, update `banned_cloud_agents`, `diy_today`, `notes`, and `next_step`.

---

## Research prompts (public only)

Use public signals — job posts mentioning on-prem / air-gap, security blogs, LinkedIn posts about Copilot bans, RBI/IRDAI-adjacent vendors. Do not scrape private employee data into the repo.

Suggested mix for 30 rows:

| Bucket | Count | Why |
|---|---|---|
| BFSI / fintech (on-prem core) | 12 | Highest willingness-to-pay for no-egress |
| Healthcare IT / claims / hospital systems | 8 | PHI-adjacent codebases |
| Legal-tech / compliance SaaS | 5 | Privilege + customer contracts |
| Captive IT of regulated enterprise | 5 | Cage/procurement realism |

---

## Exit criteria

- [ ] 30 org rows filled (real names or clearly still `EXAMPLE`)
- [ ] ≥5 warm intros identified
- [ ] ≥5 discovery invites queued for Day 10 window
- [ ] Hardware buy still gated on ≥2 confirmed air-gap pains
