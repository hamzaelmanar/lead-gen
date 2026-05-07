import csv
from datetime import datetime, timezone
from pathlib import Path

from models import JobRecord

DATA_DIR = Path(__file__).parent.parent / "data"
CSV_PATH = DATA_DIR / "jobs.csv"

COLUMNS = [
    "id", "title", "company", "location", "url", "source",
    "description", "relevance_score", "fit_explanation",
    "mission_types", "required_stack", "bonus_stack",
    "matched_skills", "missing_skills", "nice_to_have_match", "seniority_fit",
    "status", "hr_rep_name", "hr_rep_url", "outreach_draft",
    "outreach_artifact", "notes", "added_at", "updated_at",
]


def _ensure_csv() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    if not CSV_PATH.exists():
        with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=COLUMNS)
            writer.writeheader()


def url_exists(url: str) -> bool:
    for job in read_jobs():
        if job["url"] == url:
            return True
    return False


def append_job(record: JobRecord) -> None:
    _ensure_csv()
    with open(CSV_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writerow(record.model_dump())


def read_jobs() -> list[dict]:
    _ensure_csv()
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def update_job(job_id: str, updates: dict) -> bool:
    _ensure_csv()
    jobs = read_jobs()
    updated = False
    for job in jobs:
        if job["id"] == job_id:
            job.update(updates)
            job["updated_at"] = datetime.now(timezone.utc).isoformat()
            updated = True
            break
    if updated:
        with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=COLUMNS)
            writer.writeheader()
            writer.writerows(jobs)
    return updated


def delete_job(job_id: str) -> bool:
    _ensure_csv()
    jobs = read_jobs()
    filtered = [j for j in jobs if j["id"] != job_id]
    if len(filtered) == len(jobs):
        return False
    with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(filtered)
    return True
