# Commit log — job-lead-gen

Ordered chronologically. Push in this order for a clean history.

---

## 1. `feat: initial project scaffold`
Files: `extension/manifest.json`, `extension/popup/popup.html`, `extension/popup/popup.js`, `extension/popup/popup.css`, `extension/background.js`, `backend/app.py`, `backend/models.py`, `backend/crm.py`, `backend/scorer.py`, `requirements.txt`, `.env.example`, `.gitignore`, `data/.gitkeep`

Initial structure: Chrome MV3 extension + FastAPI backend + CSV storage + Mistral scoring skeleton.

---

## 2. `feat(extension): WTTJ content script`
Files: `extension/content/wttj.js`

Scrapes title (h2), company (data-testid fallback chain), location (URL slug), description (data-testid sections). MutationObserver for SPA navigation.

---

## 3. `feat(extension): LinkedIn content script`
Files: `extension/content/linkedin.js`

Extracts title + company from `document.title` (stable across deploys). Location from span heuristic. Description from `#job-details` with fallback selector chain. Polls until description is populated before responding to popup.

---

## 4. `feat(backend): URL deduplication guard`
Files: `backend/crm.py`

`url_exists()` check before insert. Returns HTTP 409 if job already in CSV. Extension popup shows "Already saved." on duplicate.

---

## 5. `feat(streamlit): CRM dashboard`
Files: `streamlit/app.py`

Funnel metrics by status. Filterable jobs table. Detail/edit panel: status, HR rep, notes, outreach artifact. Reads from CSV via FastAPI.

---

## 6. `feat: add outreach_artifact field`
Files: `backend/models.py`, `backend/crm.py`, `streamlit/app.py`

New field to track what artifact was built and sent for each job. Displayed as text area in detail panel with helper tooltip.

---

## 7. `fix(streamlit): replace NaN with empty string on CSV load`
Files: `streamlit/app.py`

Added `.fillna("")` on `pd.read_csv()` to prevent "nan" strings rendering in detail panel.

---

## 8. `feat(backend): structured job extraction`
Files: `backend/scorer.py`, `backend/models.py`, `backend/crm.py`, `backend/app.py`

Single Mistral call now returns:
- `relevance_score` (0–10)
- `fit_explanation` (one sentence)
- `mission_types` (list: pipeline / transformation / cloud_migration / analytics_engineering / data_platform / consulting)
- `required_stack` (list of required tools)
- `bonus_stack` (list of nice-to-have tools)
- `seniority_fit` (0 = in range / 1 = stretch / 2 = out of league)

Lists stored as JSON strings in CSV. Candidate profile updated: ~3 years experience, 7 target cities.

---

## 9. `feat(streamlit): display structured extraction in detail panel`
Files: `streamlit/app.py`

Detail panel now shows mission types, required stack, bonus stack as inline badges. Seniority fit shown as ✅ / ⚠️ / 🔴 label next to score.
