// Content script — APEC
// Selectors may need adjustment after testing on live pages.

let cachedJob = null;

function extractJob() {
  const url = window.location.href;

  const title =
    document.querySelector(".title-offre")?.innerText.trim() ||
    document.querySelector("h1")?.innerText.trim() ||
    "";

  const company =
    document.querySelector(".informations-entreprise .name")?.innerText.trim() ||
    document.querySelector('[data-automation="company-name"]')?.innerText.trim() ||
    "";

  const location =
    document.querySelector(".lieu-offre")?.innerText.trim() ||
    document.querySelector('[data-automation="job-location"]')?.innerText.trim() ||
    "";

  const description =
    document.querySelector(".details-offre")?.innerText.trim() ||
    document.querySelector(".job-description")?.innerText.trim() ||
    "";

  if (!title) return null;

  return { title, company, location, description, source: "apec", url };
}

cachedJob = extractJob();

chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
  if (msg.type === "GET_JOB_DATA") {
    sendResponse(cachedJob || extractJob());
  }
  return true;
});
