const BACKEND_URL = "http://localhost:8000/api/ingest";

document.addEventListener("DOMContentLoaded", async () => {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  const loading = document.getElementById("loading");
  const noJob = document.getElementById("no-job");
  const form = document.getElementById("job-form");

  let jobData = null;
  try {
    jobData = await chrome.tabs.sendMessage(tab.id, { type: "GET_JOB_DATA" });
  } catch (_) {
    // Content script not active on this page.
  }

  loading.classList.add("hidden");

  if (!jobData) {
    noJob.classList.remove("hidden");
    return;
  }

  form.classList.remove("hidden");
  document.getElementById("title").value = jobData.title || "";
  document.getElementById("company").value = jobData.company || "";
  document.getElementById("location").value = jobData.location || "";
  document.getElementById("source").value = jobData.source || "";
  document.getElementById("url").value = jobData.url || "";

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const saveBtn = document.getElementById("save-btn");
    const statusMsg = document.getElementById("status-msg");

    saveBtn.disabled = true;
    saveBtn.textContent = "Saving…";

    const payload = {
      title: document.getElementById("title").value.trim(),
      company: document.getElementById("company").value.trim(),
      location: document.getElementById("location").value.trim(),
      source: document.getElementById("source").value.trim(),
      url: document.getElementById("url").value.trim(),
      description: jobData.description || "",
    };

    try {
      const res = await fetch(BACKEND_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      if (res.ok) {
        const data = await res.json();
        statusMsg.textContent = `Saved — score ${data.relevance_score}/10`;
        statusMsg.className = "success";
      } else if (res.status === 409) {
        statusMsg.textContent = "Already saved.";
        statusMsg.className = "success";
      } else {
        throw new Error(`Server error ${res.status}`);
      }
    } catch (err) {
      statusMsg.textContent = `Error: ${err.message}. Is the backend running?`;
      statusMsg.className = "error";
      saveBtn.disabled = false;
      saveBtn.textContent = "Save job";
    }
  });
});
