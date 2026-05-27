const form = document.querySelector("#passportForm");
const sampleButton = document.querySelector("#sampleButton");
const runButton = document.querySelector("#runButton");
const healthText = document.querySelector("#healthText");
const statusDot = document.querySelector(".status-dot");
const scoreGrid = document.querySelector("#scoreGrid");
const narrativeList = document.querySelector("#narrativeList");
const gtmPlan = document.querySelector("#gtmPlan");
const cacheState = document.querySelector("#cacheState");
const requestId = document.querySelector("#requestId");
const datasetVersion = document.querySelector("#datasetVersion");
const methodology = document.querySelector("#methodology");
const sourceNotes = document.querySelector("#sourceNotes");
const cacheHits = document.querySelector("#cacheHits");
const totalRequests = document.querySelector("#totalRequests");

const samplePayload = {
  brand_name: "HerbalGlow",
  category: "Functional Beverage",
  selling_points: ["Low sugar", "Plant-based ingredients", "Portable daily energy"],
  target_countries: ["SG", "MY", "ID"],
};

function selectedCountries() {
  return [...document.querySelectorAll('input[name="countries"]:checked')].map(
    (input) => input.value,
  );
}

function payloadFromForm() {
  const sellingPoints = document
    .querySelector("#sellingPoints")
    .value.split("\n")
    .map((item) => item.trim())
    .filter(Boolean);

  return {
    brand_name: document.querySelector("#brandName").value.trim(),
    category: document.querySelector("#category").value.trim(),
    selling_points: sellingPoints,
    target_countries: selectedCountries(),
  };
}

function renderScores(details) {
  scoreGrid.innerHTML = "";
  Object.values(details).forEach((detail) => {
    const row = document.createElement("div");
    row.className = "score-row";
    row.innerHTML = `
      <span class="country-code">${detail.country}</span>
      <span class="bar-track" aria-label="${detail.country} score ${detail.score}">
        <span class="bar-fill" style="width: ${detail.score}%"></span>
      </span>
      <span class="score-value">${detail.score}</span>
    `;
    scoreGrid.append(row);
  });
}

function renderNarratives(narratives) {
  narrativeList.innerHTML = "";
  narratives.forEach((narrative) => {
    const item = document.createElement("article");
    item.className = "narrative-item";
    item.innerHTML = `
      <h4>${narrative.country}</h4>
      <p><strong>Positioning:</strong> ${narrative.localized_positioning}</p>
      <p><strong>PDP copy:</strong> ${narrative.pdp_hero_copy}</p>
      <p><strong>Risk:</strong> ${narrative.risk_warning}</p>
    `;
    narrativeList.append(item);
  });
}

function renderPlan(plan) {
  gtmPlan.innerHTML = "";
  plan.forEach((step) => {
    const item = document.createElement("article");
    item.className = "timeline-item";
    item.innerHTML = `
      <h4>Days ${step.days}</h4>
      <p>${step.task}</p>
      <p><strong>KPI:</strong> ${step.target_kpi}</p>
    `;
    gtmPlan.append(item);
  });
}

async function refreshMetrics() {
  const response = await fetch("/api/v1/metrics");
  if (!response.ok) {
    return;
  }
  const metrics = await response.json();
  cacheHits.textContent = metrics.cache_hits;
  totalRequests.textContent = metrics.total_requests;
}

async function loadMarketData() {
  const response = await fetch("/api/v1/market-data");
  const data = await response.json();
  datasetVersion.textContent = data.version;
  methodology.textContent = data.methodology;
  sourceNotes.innerHTML = "";
  data.source_notes.forEach((note) => {
    const item = document.createElement("li");
    item.textContent = note;
    sourceNotes.append(item);
  });
}

async function checkHealth() {
  try {
    const response = await fetch("/health");
    if (!response.ok) {
      throw new Error("API unavailable");
    }
    healthText.textContent = "API ready";
    statusDot.classList.add("ready");
  } catch {
    healthText.textContent = "API offline";
    statusDot.classList.remove("ready");
  }
}

async function runPassport(event) {
  event.preventDefault();
  runButton.disabled = true;
  runButton.textContent = "Running";
  scoreGrid.innerHTML = '<div class="empty-state">Scoring selected countries...</div>';

  try {
    const response = await fetch("/api/v1/incubate", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "x-request-id": `dashboard-${Date.now()}`,
      },
      body: JSON.stringify(payloadFromForm()),
    });

    if (!response.ok) {
      throw new Error(await response.text());
    }

    const data = await response.json();
    cacheState.textContent = `Cache ${response.headers.get("x-cache") ?? "miss"}`;
    requestId.textContent = response.headers.get("x-request-id") ?? "Request complete";
    renderScores(data.market_entry_details);
    renderNarratives(data.brand_narratives);
    renderPlan(data.gtm_30_day_plan);
    await refreshMetrics();
  } catch (error) {
    scoreGrid.innerHTML = `<div class="empty-state">${error.message}</div>`;
  } finally {
    runButton.disabled = false;
    runButton.textContent = "Run passport";
  }
}

sampleButton.addEventListener("click", () => {
  document.querySelector("#brandName").value = samplePayload.brand_name;
  document.querySelector("#category").value = samplePayload.category;
  document.querySelector("#sellingPoints").value = samplePayload.selling_points.join("\n");
  document.querySelectorAll('input[name="countries"]').forEach((input) => {
    input.checked = samplePayload.target_countries.includes(input.value);
  });
});

form.addEventListener("submit", runPassport);

scoreGrid.innerHTML = '<div class="empty-state">Run a passport to populate country scores.</div>';
narrativeList.innerHTML = '<div class="empty-state">Narratives will appear after scoring.</div>';
gtmPlan.innerHTML = '<div class="empty-state">GTM plan will appear after scoring.</div>';

await checkHealth();
await loadMarketData();
await refreshMetrics();
