// Content script — LinkedIn
// LinkedIn uses obfuscated/hashed class names that change on every deploy.
// We extract from stable sources: document.title, data-testid, and text patterns.
// Only runs on /jobs/view/ (standalone page), not the search side panel.

let cachedJob = null;

function extractJob() {
  const url = window.location.href;
  if (!url.includes("/jobs/view/")) return null;

  // Title + company — document.title is always "Job Title | Company | LinkedIn"
  // or "(N) Job Title | Company | LinkedIn" when there are notifications.
  const rawTitle = document.title.replace(/^\(\d+\)\s*/, "");
  const parts = rawTitle.split(" | ");
  const title = parts[0]?.trim() || "";
  const company = parts[1]?.trim() || "";

  // Skip if title hasn't loaded yet (still showing default "LinkedIn" title).
  if (!title || title === "LinkedIn") return null;

  // Location — first span whose text looks like a location (contains comma, short).
  const locationEl = [...document.querySelectorAll("span")].find((el) => {
    const t = el.innerText?.trim();
    return t && t.includes(",") && t.length < 80 && !t.startsWith(",");
  });
  const location = locationEl?.innerText.trim() || "";

  // Description — try stable selectors in order of reliability.
  // LinkedIn changes class names frequently; use id and data-testid where possible.
  const descSelectors = [
    "#job-details",
    ".jobs-description__content",
    ".jobs-description-content__text",
    ".jobs-box__html-content",
    '[data-testid="job-details-content"]',
    '[data-testid="expandable-text-box"]',
  ];
  let description = "";
  for (const sel of descSelectors) {
    const el = document.querySelector(sel);
    if (el && el.innerText.trim()) {
      description = el.innerText.trim();
      break;
    }
  }

  console.debug("[job-lead-gen] LinkedIn extract →", { title, company, location });

  return { title, company, location, description, source: "linkedin", url };
}

// Wait for document.title to be populated (contains " | LinkedIn").
function waitForRender(callback, timeout = 8000) {
  const check = () => {
    const t = document.title.replace(/^\(\d+\)\s*/, "");
    return t.includes(" | ") && !t.startsWith("LinkedIn");
  };
  if (check()) { callback(); return; }
  const deadline = Date.now() + timeout;
  const observer = new MutationObserver(() => {
    if (check()) { observer.disconnect(); callback(); }
    else if (Date.now() > deadline) { observer.disconnect(); }
  });
  observer.observe(document.head || document.documentElement, { subtree: true, characterData: true, childList: true });
}

waitForRender(() => { cachedJob = extractJob(); });

// Re-extract on SPA navigation.
let lastUrl = location.href;
const navObserver = new MutationObserver(() => {
  if (location.href !== lastUrl) {
    lastUrl = location.href;
    cachedJob = null;
    waitForRender(() => { cachedJob = extractJob(); });
  }
});
navObserver.observe(document.body, { childList: true, subtree: true });

chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
  if (msg.type === "GET_JOB_DATA") {
    // Poll until both title AND description are present (description loads after title on LinkedIn).
    let attempts = 0;
    const interval = setInterval(() => {
      const job = extractJob();
      attempts++;
      const hasDescription = job && job.description && job.description.length > 20;
      if (hasDescription || attempts >= 20) {
        clearInterval(interval);
        sendResponse(job || null);
      }
    }, 400);
    return true;
  }
});
