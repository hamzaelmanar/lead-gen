import json
import uuid
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from models import JobPosting, JobRecord, JobUpdate
from crm import append_job, read_jobs, update_job, delete_job, url_exists
from scorer import score_job

app = FastAPI(title="Job Lead Gen API")

# Allow requests from the Chrome extension and the local Streamlit UI.
# This server is local-only — never expose it to the internet.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/ingest", status_code=201)
def ingest(posting: JobPosting):
    if url_exists(posting.url):
        raise HTTPException(status_code=409, detail="Job already saved.")
    result = score_job(posting)
    now = datetime.now(timezone.utc).isoformat()
    record = JobRecord(
        id=str(uuid.uuid4()),
        title=posting.title,
        company=posting.company,
        location=posting.location,
        url=posting.url,
        source=posting.source,
        description=posting.description,
        relevance_score=result["score"],
        fit_explanation=result["fit_explanation"],
        mission_types=json.dumps(result["mission_types"]),
        required_stack=json.dumps(result["required_stack"]),
        bonus_stack=json.dumps(result["bonus_stack"]),
        matched_skills=json.dumps(result["matched_skills"]),
        missing_skills=json.dumps(result["missing_skills"]),
        nice_to_have_match=json.dumps(result["nice_to_have_match"]),
        seniority_fit=result["seniority_fit"],
        added_at=now,
        updated_at=now,
    )
    append_job(record)
    return {"id": record.id, "relevance_score": result["score"], "fit_explanation": result["fit_explanation"]}


@app.get("/api/jobs")
def list_jobs():
    return read_jobs()


@app.patch("/api/jobs/{job_id}")
def patch_job(job_id: str, updates: JobUpdate):
    ok = update_job(job_id, updates.model_dump(exclude_none=True))
    if not ok:
        raise HTTPException(status_code=404, detail="Job not found")
    return {"updated": True}


@app.delete("/api/jobs/{job_id}", status_code=204)
def remove_job(job_id: str):
    ok = delete_job(job_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Job not found")
