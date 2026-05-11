# lead-gen — Build Plan

## Phase 1 — DONE (May 7, 2026)
- [x] Chrome extension: WTTJ + LinkedIn capture
- [x] FastAPI backend: ingest, list, patch, delete endpoints
- [x] Mistral scoring: 9-field structured output (score, fit_explanation, mission_types, required_stack, bonus_stack, matched_skills, missing_skills, nice_to_have_match, seniority_fit)
- [x] CSV CRM + Streamlit dashboard (funnel metrics, table, detail panel, inline delete)
- [x] `backend/persona.md` — candidate profile, edit to update scoring context
- [x] `scripts/backfill_scores.py` — rescore stale/all rows from terminal (`--force`)

---

## Phase 2 — Corpus expansion + analysis

### Build (infra)
- [ ] Indeed content script — `extension/content/indeed.js` + manifest entry
- [ ] HelloWork content script — `extension/content/hellowork.js` + manifest entry

### Accumulation pause
- Browse normally across all 4 platforms for ~1–2 weeks
- Target: 50–80 captured jobs across sources

### Finish (analysis)
- [ ] `scripts/export_market_signal.py` — aggregate `required_stack` frequency across top-scoring jobs → exports to Greenlight's `offers/` dir (descriptions → `extract_skills.py` → rebuild `persona_gap`)
- [ ] Aggregate gap view in Streamlit: `GROUP BY skill, source` — what does the market actually require, by platform?

### Tiny pleasure (Speed 2)
- [ ] Notebook: platform distribution analysis
  - Stack profiles by source (WTTJ vs. Indeed vs. HelloWork)
  - Seniority distribution per platform
  - Score distribution per platform
  - No deliverable required — curiosity-driven

---

## Product idea — Persona ingestion (deferred)
The persona should be auto-generated from 3 sources of truth:
1. **CV (PDF upload)** — professional experience, titles, dates, responsibilities, education
2. **GitHub URL** — repo names, language distribution, activity, confirms claimed projects exist
3. **LinkedIn URL** — ingested via content script on `linkedin.com/in/<slug>` while browsing (logged-in context avoids scraping blocks)

UX concept: a **"Persona" tab or button** in the extension popup. User pastes/uploads sources once → backend extracts + structures into `persona.md` → scoring uses it automatically from that point.

Harder parts:
- PDF parsing (messy — consider sending raw text to Mistral for extraction)
- LinkedIn: server-side scraping blocked; content script on own profile page is the reliable path
- GitHub: public API, straightforward

This makes lead-gen a general product, not a personal tool.

---

## Decision deferred
BSP3 stack choice (Snowflake vs. Tableau vs. other) — wait for aggregate data to answer it, not assumptions.

---

## Greenlight connection
lead-gen corpus → Greenlight market signal via export script.
- lead-gen `description` column = cleaned text Greenlight already knows how to process
- Pipe: `export_market_signal.py` dumps descriptions as `.txt` into `greenlight/offers/`
- Greenlight `extract_skills.py` → DuckDB → `persona_gap` rebuilt with real cross-platform data
- Two dashboards, one thin pipe. No merge, no shared backend.
