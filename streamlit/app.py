import json
import pandas as pd
import requests
import streamlit as st
from pathlib import Path

CSV_PATH = Path(__file__).parent.parent / "data" / "jobs.csv"
API_URL = "http://localhost:8000/api/jobs"

STATUSES = ["added", "reviewed", "applied", "outreached", "interacted", "dmed", "replied", "closed"]
STATUS_ICON = {
    "added": "🔵", "reviewed": "🟡", "applied": "🟠", "outreached": "🟣",
    "interacted": "🟢", "dmed": "🔷", "replied": "✅", "closed": "⬛",
}

st.set_page_config(page_title="Job Lead Gen", layout="wide")
st.title("Job Lead Gen — CRM")


@st.cache_data(ttl=5)
def load_jobs() -> pd.DataFrame:
    if not CSV_PATH.exists():
        return pd.DataFrame()
    return pd.read_csv(CSV_PATH).fillna("")


df = load_jobs()

if df.empty:
    st.info("No jobs yet. Browse a job posting and click Save in the extension.")
    st.stop()

# --- Sidebar filters ---
st.sidebar.header("Filters")
status_filter = st.sidebar.multiselect("Status", STATUSES, default=STATUSES)
sources = df["source"].dropna().unique().tolist()
source_filter = st.sidebar.multiselect("Source", sources, default=sources)

filtered = df[df["status"].isin(status_filter) & df["source"].isin(source_filter)].copy()

# --- Funnel metrics ---
st.subheader("Funnel")
cols = st.columns(len(STATUSES))
for col, status in zip(cols, STATUSES):
    count = int((df["status"] == status).sum())
    col.metric(f"{STATUS_ICON[status]} {status}", count)

st.divider()

# --- Jobs table ---
st.subheader(f"Jobs ({len(filtered)})")
display_cols = ["title", "company", "location", "source", "relevance_score", "status", "added_at"]
st.dataframe(
    filtered[[c for c in display_cols if c in filtered.columns]],
    use_container_width=True,
    hide_index=True,
)

# --- Detail / edit panel ---
st.divider()
if filtered.empty:
    st.stop()

options = (filtered["title"] + " — " + filtered["company"]).tolist()
selected = st.selectbox("Select job to manage", options)
job = filtered[filtered["title"] + " — " + filtered["company"] == selected].iloc[0]

col1, col2 = st.columns(2)

with col1:
    st.markdown(f"**[{job['title']}]({job['url']})**  \n{job['company']} · {job.get('location', '')}")
    seniority_label = {0: "✅ in range", 1: "⚠️ stretch", 2: "🔴 out of league"}.get(
        int(job["seniority_fit"]) if str(job.get("seniority_fit", "")).isdigit() else -1, "—"
    )
    st.caption(
        f"Source: {job['source']} | "
        f"Score: {job.get('relevance_score', '—')} | "
        f"Seniority: {seniority_label} | "
        f"Added: {str(job['added_at'])[:10]}"
    )
    if job.get("fit_explanation"):
        st.info(job["fit_explanation"])

    # Structured extraction
    def _parse_list(val):
        try:
            return json.loads(val) if val else []
        except Exception:
            return []

    mission_types = _parse_list(job.get("mission_types"))
    required_stack = _parse_list(job.get("required_stack"))
    bonus_stack = _parse_list(job.get("bonus_stack"))

    if mission_types:
        st.markdown("**Mission:** " + " · ".join(f"`{m}`" for m in mission_types))
    if required_stack:
        st.markdown("**Required stack:** " + " · ".join(f"`{s}`" for s in required_stack))
    if bonus_stack:
        st.markdown("**Bonus stack:** " + " · ".join(f"`{s}`" for s in bonus_stack))

    if job.get("description"):
        with st.expander("Job description"):
            st.text(job["description"])

with col2:
    current_status = job["status"] if job["status"] in STATUSES else "added"
    new_status = st.selectbox("Status", STATUSES, index=STATUSES.index(current_status))
    hr_rep_name = st.text_input("HR Rep name", value=job.get("hr_rep_name") or "")
    hr_rep_url = st.text_input("HR Rep LinkedIn URL", value=job.get("hr_rep_url") or "")
    outreach_artifact = st.text_area(
        "Outreach artifact",
        value=job.get("outreach_artifact") or "",
        help="What you built and sent: repo link, analysis, demo clip, etc.",
    )
    notes = st.text_area("Notes", value=job.get("notes") or "")

    if st.button("Update", type="primary"):
        res = requests.patch(
            f"{API_URL}/{job['id']}",
            json={
                "status": new_status,
                "hr_rep_name": hr_rep_name,
                "hr_rep_url": hr_rep_url,
                "outreach_artifact": outreach_artifact,
                "notes": notes,
            },
        )
        if res.ok:
            st.success("Updated")
            st.cache_data.clear()
            st.rerun()
        else:
            st.error(f"Backend error: {res.status_code}")
