# Handoff — Hamza System (May 4, 2026)

## What This Folder Is
Central workspace for Hamza's job search + personal branding system.
Open this folder in VS Code to continue with full context.

Memory files live at:
`C:\Users\PC\AppData\Roaming\Code\User\globalStorage\github.copilot-chat\memory-tool\memories\`
- `hamza_brand_strategy.md` — strategy, TODO, editorial line, outreach, projects
- `hamza_life_system.md` — FSB framework, daily structure, meal prep, mise en place
- `linkedin-algorithm.md` — algorithm mechanics reference

---

## Current State (May 4, 2026 EOD)

### Active Chantiers

**1. Platform branding** — UNSTARTED. All profiles need sync: photo + cover (LinkedIn), job descriptions, education. APEC/WTTJ/Tekkit/Indeed/HelloWork state unknown. Blocks application quality.

**2. Applications wave** — Phase 3 not yet started. Previous: BNP, BPCE, CA, lesfurets (Apr 2026). Minimum: 5/week across all platforms. NOW: manual-first, will be automated by BSP2.

**3. LinkedIn network + DM** — UNSTARTED as structured wave. No target list built yet. Strategy = permissionless apprenticeship (Hormozi/Butcher): build artifact first, send result, don't ask. Old fallback: why-what-question structure. Outreach minimum: 3 sends/week (one artifact can serve multiple sends).

**4. Editorial line**
- Thu May 8: micro-post — DE story, hackathon APIs/schema decisions under pressure. Blockchain = setting not subject. End with open question.
- ~Wed May 13: pillar — Greenlight demo video (30-90s, silent, text overlays as captions, square/vertical, native upload)
- ~May 27: TBD (likely job-lead-gen story)

**5. BSP2 — `job-lead-gen`** (Build cycle starts Tue May 12)
Agentic job search pipeline:
- Ingest job postings (LinkedIn/APEC/WTTJ)
- Parse + score relevance via LLM (reuse Mistral AI from Greenlight)
- Enrich: find HR rep per company
- CRM state machine: added → interacted → DMed → replied → outcome (CSV or Notion)
- Generate personalized outreach drafts
- **Key design note:** outreach sequence has human timing dependencies — state transitions need waiting logic, not instant chaining.

**6. BSP3 — `retail-analytics-pipeline`** (deferred post-BSP2)
Snowflake + dbt + Tableau + Terraform. Closes Greenlight-identified skill gaps (Snowflake 7, Tableau 6, BigQuery 5). Narrative: "Greenlight told me to build this. So I did."

---

## This Week (May 5–11) — Default week pattern

| Day | Type | Focus |
|---|---|---|
| Mon May 5 | Promote | Platform branding (LinkedIn photo/cover/descriptions) + batch applications |
| Tue May 6 | Build | — (empty, Finish-heavy week) or start job-lead-gen spec |
| Wed May 7 | Build | — |
| Thu May 8 | Finish | Micro-post draft → publish (Wed 9AM peak, Thu fallback) |
| Fri May 9 | Promote | Outreach sends + engage on post |

---

## Decisions Made Today
- `hmm-modelling-for-lps` → dropped from portfolio
- BSP2 = `job-lead-gen` (not retail pipeline) — utility over showcase
- retail pipeline → BSP3
- Outreach strategy = permissionless apprenticeship. 3 sends/week, one artifact can cover multiple.
- Micro-post publish: Thu not Fri (algorithm peak is Wed-Thu)
- Greenlight video: 30-90s max, silent + text overlays, native upload, square or vertical
- Notion TODO system → future iteration, may tie into job-lead-gen CRM via Notion API
- LinkedIn algorithm .md written and stored in memory

---

## Open Questions / Deferred
- BSP2 state machine design (waiting logic for outreach sequence) — spec when starting Build cycle
- Meal prep menu structure — deferred
- Flatmate proposal for mise en place — pending (Hamza to draft + submit to D and B)
- LinkedIn networking target list — needs initial batch before DM wave starts
- Play scheduling — deferred
