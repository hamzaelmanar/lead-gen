import json
import os
from pathlib import Path

from dotenv import load_dotenv
from mistralai.client import Mistral

from models import JobPosting

load_dotenv(Path(__file__).parent.parent / ".env")

_PERSONA = (Path(__file__).parent / "persona.md").read_text(encoding="utf-8")

_CLIENT: Mistral | None = None


def _client() -> Mistral:
    global _CLIENT
    if _CLIENT is None:
        api_key = os.getenv("MISTRAL_API_KEY")
        if not api_key:
            raise ValueError("MISTRAL_API_KEY not set in .env")
        _CLIENT = Mistral(api_key=api_key)
    return _CLIENT


_PROMPT = """\
You are evaluating a job posting for a candidate targeting Analytics Engineer / Data Engineer roles in France.

Candidate profile:
{persona}

Job posting:
Title: {title}
Company: {company}
Location: {location}
Description:
{description}

Analyze this posting and return a JSON object with exactly these keys:
- "score": integer 0-10 — overall relevance. Penalize hard (−2 to −3 pts) for each required skill the candidate is missing. Be lenient on nice-to-have gaps.
- "fit_explanation": one sentence (max 20 words) explaining the score
- "mission_types": list of strings — role focus areas. Use only: ["pipeline", "transformation", "cloud_migration", "analytics_engineering", "data_platform", "consulting"]
- "required_stack": list of strings — tools/technologies explicitly required
- "bonus_stack": list of strings — tools/technologies listed as nice-to-have or appreciated
- "matched_skills": list of strings — required skills the candidate clearly has
- "missing_skills": list of strings — required skills the candidate is weak on or missing
- "nice_to_have_match": list of strings — nice-to-have items the candidate's profile matches (e.g. startup experience, international data, AI/ML curiosity)
- "seniority_fit": integer — 0 if years of experience asked is clearly in range (0-3 years), 1 if reachable stretch (3-5 years), 2 if out of league (5+ years or explicit senior/lead title required)

Return only valid JSON, no markdown."""


def score_job(job: JobPosting) -> dict:
    """Return enriched scoring dict with score, explanation, and structured fields."""
    default = {
        "score": 5, "fit_explanation": "",
        "mission_types": [], "required_stack": [], "bonus_stack": [],
        "matched_skills": [], "missing_skills": [], "nice_to_have_match": [],
        "seniority_fit": 0,
    }
    try:
        prompt = _PROMPT.format(
            persona=_PERSONA,
            title=job.title,
            company=job.company,
            location=job.location,
            description=job.description[:3000],  # cap to avoid token overflow
        )
        response = _client().chat.complete(
            model="mistral-small-latest",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=500,
            response_format={"type": "json_object"},
        )
        raw = response.choices[0].message.content
        parsed = json.loads(raw)
        return {
            "score": max(0, min(10, int(parsed.get("score", 5)))),
            "fit_explanation": parsed.get("fit_explanation", ""),
            "mission_types": parsed.get("mission_types", []),
            "required_stack": parsed.get("required_stack", []),
            "bonus_stack": parsed.get("bonus_stack", []),
            "matched_skills": parsed.get("matched_skills", []),
            "missing_skills": parsed.get("missing_skills", []),
            "nice_to_have_match": parsed.get("nice_to_have_match", []),
            "seniority_fit": max(0, min(2, int(parsed.get("seniority_fit", 0)))),
        }
    except Exception as e:
        return {**default, "fit_explanation": f"Scoring error: {e}"}
