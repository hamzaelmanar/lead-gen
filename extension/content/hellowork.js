// Content script — HelloWork (hellowork.com)
// HelloWork is a React SPA. Job pages match /fr-fr/emploi/*.html
// Selectors are based on stable structural patterns (h1, data-cy attributes).

let cachedJob = null;

function extractJob() {
  const url = window.location.href;
  if (!url.includes("/emploi/")) return null;

  // Title
  const titleEl =
    document.querySelector('[data-cy="job-title"]') ||
    document.querySelector("h1.tw-heading-xl") ||
    document.querySelector("h1");
  const title = titleEl?.innerText.trim() || "";
  if (!title) return null;

  // Company
  const companyEl =
    document.querySelector('[data-cy="company-name"]') ||
    document.querySelector('a[href*="/entreprise/"]') ||
    document.querySelector(".company-name");
  const company = companyEl?.innerText.trim() || "";

  // Location — HelloWork typically shows city in a tag/badge near the title
  const locationEl =
    document.querySelector('[data-cy="job-location"]') ||
    document.querySelector('[aria-label*="Localisation"]') ||
    [...document.querySelectorAll("li, span")].find((el) => {
      const t = el.innerText?.trim();
      return t && t.length < 60 && t.length > 2 &&
        (t.includes("Paris") || t.includes("Lyon") || t.includes("Remote") ||
         t.includes("Télétravail") || t.includes("France") || t.match(/^\w[\w\s-]{1,40}(?:\s\(\d{2}\))?$/));
    });
  const location = locationEl?.innerText.trim() || "";

  // Description
  const descEl =
    document.querySelector('[data-cy="job-description"]') ||
    document.querySelector(".job-description") ||
    document.querySelector('[class*="description"]') ||
    document.querySelector("article");
  const description = descEl?.innerText.trim() || "";

  console.debug("[job-lead-gen] HelloWork extract →", { title, company, location });

  return { title, company, location, description, source: "hellowork", url };
}

function waitForRender(callback, timeout = 8000) {
  const check = () => {
    const el =
      document.querySelector('[data-cy="job-title"]') ||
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
    const immediate = cachedJob || extractJob();
    if (immediate && immediate.title) {
      sendResponse(immediate);
      return true;
    }
    // Poll up to 20x waiting for description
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
