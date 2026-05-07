// Content script — Welcome to the Jungle
// WTTJ is a React SPA — content renders after document_idle.
// Title is rendered as h2 (not h1). We wait for it before extracting.

let cachedJob = null;

function extractJob() {
  const url = window.location.href;
  if (!url.includes("/jobs/")) return null;

  const titleEl =
    document.querySelector('[data-testid="job-title"]') ||
    document.querySelector("h2");
  const title = titleEl?.innerText.trim() || "";

  const companyEl =
    document.querySelector('[data-testid="company-title"]') ||
    document.querySelector('[data-testid="company-name"]') ||
    document.querySelector('a[href*="/companies/"] span') ||
    document.querySelector('a[href*="/companies/"]');
  const company = companyEl?.innerText.trim() || "";

  // Location — extracted from the URL slug (e.g. "…_paris" → "Paris").
  // More reliable than DOM selectors since WTTJ has no location data-testid.
  const slugParts = url.split("/jobs/")[1]?.split("_");
  const rawLocation = slugParts?.[1] || "";
  const location = rawLocation.charAt(0).toUpperCase() + rawLocation.slice(1);

  // Description — combine posting body + required profile for richer scoring.
  const descParts = [
    document.querySelector('[data-testid="job-section-description"]')?.innerText.trim(),
    document.querySelector('[data-testid="job-section-experience"]')?.innerText.trim(),
  ].filter(Boolean);
  const description = descParts.join("\n\n");

  console.debug("[job-lead-gen] WTTJ extract →", { title, company, location });

  if (!title) return null;
  return { title, company, location, description, source: "wttj", url };
}

// Wait for the h1 (React render) before first extract.
function waitForRender(callback, timeout = 8000) {
  if (document.querySelector("h2")) {
    callback();
    return;
  }
  const deadline = Date.now() + timeout;
  const observer = new MutationObserver(() => {
    if (document.querySelector("h2")) {
      observer.disconnect();
      callback();
    } else if (Date.now() > deadline) {
      observer.disconnect();
    }
  });
  observer.observe(document.body, { childList: true, subtree: true });
}

waitForRender(() => {
  cachedJob = extractJob();
});

// Also re-extract on SPA navigation (URL changes within the app).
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
    if (immediate) {
      sendResponse(immediate);
      return true;
    }
    // React may still be rendering — poll every 500ms for up to 5s.
    let attempts = 0;
    const interval = setInterval(() => {
      const job = extractJob();
      attempts++;
      if (job || attempts >= 10) {
        clearInterval(interval);
        sendResponse(job || null);
      }
    }, 500);
    return true; // keep message channel open for async response
  }
});
