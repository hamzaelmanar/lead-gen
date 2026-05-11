"""
Rescore stale rows in data/jobs.csv using the current scorer.py prompt.

Usage:
  python scripts/backfill_scores.py           # only rows with empty matched_skills
  python scripts/backfill_scores.py --force   # rescore every row
"""
import json
import sys
from pathlib import Path

import pandas as pd

# Make backend importable from project root
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

# Activate .venv packages if running from project root without venv active
_venv_site = Path(__file__).parent.parent / ".venv" / "Lib" / "site-packages"
if _venv_site.exists():
    sys.path.insert(0, str(_venv_site))

from models import JobPosting  # noqa: E402
from scorer import score_job   # noqa: E402

CSV_PATH = Path(__file__).parent.parent / "data" / "jobs.csv"


def main(force: bool = False) -> None:
    if not CSV_PATH.exists():
        print("No jobs.csv found. Nothing to do.")
        return

    df = pd.read_csv(CSV_PATH).fillna("")

    if force:
        indices = df.index.tolist()
        print(f"--force: rescoring all {len(indices)} rows")
    else:
        indices = df[df["matched_skills"] == ""].index.tolist()
        print(f"Stale rows (empty matched_skills): {len(indices)}")

    if not indices:
        print("Nothing to rescore.")
        return

    for idx in indices:
        row = df.loc[idx]
        job = JobPosting(
            title=str(row["title"]),
            company=str(row["company"]),
            location=str(row.get("location", "")),
            url=str(row["url"]),
            source=str(row["source"]),
            description=str(row.get("description", "")),
        )
        result = score_job(job)
        df.at[idx, "relevance_score"] = result["score"]
        df.at[idx, "fit_explanation"] = result["fit_explanation"]
        df.at[idx, "mission_types"] = json.dumps(result["mission_types"])
        df.at[idx, "required_stack"] = json.dumps(result["required_stack"])
        df.at[idx, "bonus_stack"] = json.dumps(result["bonus_stack"])
        df.at[idx, "matched_skills"] = json.dumps(result["matched_skills"])
        df.at[idx, "missing_skills"] = json.dumps(result["missing_skills"])
        df.at[idx, "nice_to_have_match"] = json.dumps(result["nice_to_have_match"])
        df.at[idx, "seniority_fit"] = result["seniority_fit"]
        # Save after each row so a crash mid-run doesn't lose progress
        df.to_csv(CSV_PATH, index=False)
        print(f"  [{idx}] {row['title']} @ {row['company']} → score {result['score']} | missing: {result['missing_skills']}")

    print(f"\nDone. {len(indices)} rows updated.")


if __name__ == "__main__":
    main(force="--force" in sys.argv)
