from pydantic import BaseModel
from typing import Optional


class JobPosting(BaseModel):
    title: str
    company: str
    location: str = ""
    source: str  # linkedin | apec | wttj
    url: str
    description: str = ""


class JobRecord(BaseModel):
    id: str
    title: str
    company: str
    location: str
    url: str
    source: str
    description: str
    relevance_score: Optional[int] = None
    fit_explanation: str = ""
    mission_types: str = ""      # JSON-encoded list, e.g. '["pipeline","transformation"]'
    required_stack: str = ""     # JSON-encoded list
    bonus_stack: str = ""        # JSON-encoded list
    matched_skills: str = ""     # JSON-encoded list
    missing_skills: str = ""     # JSON-encoded list
    nice_to_have_match: str = "" # JSON-encoded list
    seniority_fit: Optional[int] = None  # 0=in range, 1=stretch, 2=out of league
    status: str = "added"
    hr_rep_name: str = ""
    hr_rep_url: str = ""
    outreach_draft: str = ""
    outreach_artifact: str = ""
    notes: str = ""
    added_at: str
    updated_at: str


class JobUpdate(BaseModel):
    status: Optional[str] = None
    hr_rep_name: Optional[str] = None
    hr_rep_url: Optional[str] = None
    outreach_draft: Optional[str] = None
    outreach_artifact: Optional[str] = None
    notes: Optional[str] = None
