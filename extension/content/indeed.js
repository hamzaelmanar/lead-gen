// Content script — Indeed (fr.indeed.com)
// Indeed is mostly server-rendered; job detail pages are at /viewjob?jk=...
// Some dynamic rendering still applies — we poll to be safe.

let cachedJob = null;

function extractJob() {
  const url = window.location.href;
  if (!url.includes("viewjob") && !url.includes("voir-emploi")) return null;

  // Title
  const titleEl =
    document.querySelector('[data-testid="jobsearch-JobInfoHeader-title"]') ||
    document.querySelector("h1.jobTitle") ||
    document.querySelector("h1");
  const title = titleEl?.innerText.trim() || "";
  if (!title) return null;

  // Company
  const companyEl =
    document.querySelector('[data-testid="inlineHeader-companyName"] a') ||
    document.querySelector('[data-testid="inlineHeader-companyName"]') ||
    document.querySelector(".jobsearch-InlineCompanyRating-companyHeader") ||
    document.querySelector('[data-company-name="true"]');
  const company = companyEl?.innerText.trim() || "";

  // Location
  const locationEl =
    document.querySelector('[data-testid="job-location"]') ||
    document.querySelector('[data-testid="inlineHeader-companyLocation"]') ||
    document.querySelector(".jobsearch-JobInfoHeader-subtitle span:last-child");
  const location = locationEl?.innerText.trim() || "";

  // Description
  const descEl =
    document.querySelector("#jobDescriptionText") ||
    document.querySelector('[data-testid="jobsearch-JobComponent-description"]') ||
    document.querySelector(".jobsearch-jobDescriptionText");
  const description = descEl?.innerText.trim() || "";

  console.debug("[job-lead-gen] Indeed extract →", { title, company, location });

  return { title, company, location, description, source: "indeed", url };
}

function waitForRender(callback, timeout = 8000) {
  const check = () => {
    const el =
      document.querySelector('[data-testid="jobsearch-JobInfoHeader-title"]') ||
      document.querySelector("h1.jobTitle") ||
      document.querySelector("h1");
    return el && el.innerText.trim().length > 0;
  };
  if (check()) { callback(); return; }
  const deadline = Date.now() + timeout;
  const observer = new MutationObserver(() => {
    if (check()) { observer.disconnect(); callback(); }
    else if (Date.now() > deadline) { observer.disconnect(); }
  });
  observer.observe(document.body, { childList: true, subtree: true });
}

waitForRender(() => { cachedJob = extractJob(); });

// Re-extract on SPA navigation (Indeed does partial page updates).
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
    const immediate = cachedJob || extractJob();
    if (immediate && immediate.title) {
      sendResponse(immediate);
      return true;
    }
    // Poll up to 20x if description hasn't rendered yet
    let attempts = 0;
    const interval = setInterval(() => {
      attempts++;
      const job = extractJob();
      if ((job && job.description && job.description.length > 20) || attempts >= 20) {
        clearInterval(interval);
        sendResponse(job || { error: "Could not extract job data" });
      }
    }, 400);
    return true;
  }
});
