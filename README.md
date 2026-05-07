# lead-gen

Job lead pipeline — Chrome extension captures offers while browsing, FastAPI backend scores them with Mistral AI, and a Streamlit CRM dashboard tracks the full application funnel.

---

## How it works

```
Browse job board
  → Chrome extension extracts title / company / description
  → POST /api/ingest (FastAPI)
  → Mistral AI scores relevance 0–10 + structured fields
  → appended to data/jobs.csv
  → Streamlit CRM dashboard for review, status updates, outreach tracking
```

---

## Stack

| Layer | Tool |
|---|---|
| Browser capture | Chrome extension (MV3) — LinkedIn, APEC, WTTJ |
| Backend API | FastAPI + Uvicorn |
| Scoring | Mistral AI (mistral-small) |
| Storage | CSV (`data/jobs.csv`) |
| CRM dashboard | Streamlit |

---

## Local setup

### 1. Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt

# create .env from template
cp .env.example .env
# fill in MISTRAL_API_KEY

uvicorn app:app --reload
# → http://127.0.0.1:8000
```

### 2. Streamlit CRM

```bash
# from repo root (with .venv active)
streamlit run streamlit/app.py
# → http://localhost:8501
```

### 3. Chrome extension

1. Open `chrome://extensions`
2. Enable **Developer mode**
3. Click **Load unpacked** → select the `extension/` folder

The extension will inject a capture button on LinkedIn, APEC, and WTTJ job pages.

---

## Project structure

```
backend/
  app.py          FastAPI routes (ingest, list, patch)
  models.py       Pydantic models (JobPosting, JobRecord, JobUpdate)
  scorer.py       Mistral AI scoring logic
  crm.py          CSV read/write helpers
extension/
  manifest.json   Chrome MV3 manifest
  background.js   Service worker
  content/
    linkedin.js   LinkedIn job page scraper
    apec.js       APEC job page scraper
    wttj.js       WTTJ job page scraper
  popup/
    popup.html    Extension popup UI
    popup.js      Popup logic
    popup.css
streamlit/
  app.py          CRM dashboard
data/
  jobs.csv        Local job store (git-ignored in production; sample included)
```
