import { api } from "./api.js";
import { initMap, plotLocations, flyTo } from "./map.js";
import { renderDaily, renderHourly, renderWeekday } from "./charts.js";

// ── State ──────────────────────────────────────────────────────────────────
const state = {
  locations: [],
  selectedLocation: null,
  sensors: [],
  selectedSensor: null,
};

// ── DOM refs ───────────────────────────────────────────────────────────────
const $ = (id) => document.getElementById(id);
const countrySelect = $("country-select");
const locationList = $("location-list");
const sensorSelect = $("sensor-select");
const dateFrom = $("date-from");
const dateTo = $("date-to");
const analyseBtn = $("analyse-btn");
const tabBtns = document.querySelectorAll(".tab-btn");
const panels = document.querySelectorAll(".panel");

// ── Init ───────────────────────────────────────────────────────────────────
const map = initMap(handleLocationClick);
setDefaultDates();
loadCountries();

// ── Countries ──────────────────────────────────────────────────────────────
async function loadCountries() {
  try {
    const countries = await api.countries();
    countries.sort((a, b) => a.name.localeCompare(b.name));
    countries.forEach((c) => {
      const opt = document.createElement("option");
      opt.value = c.id;
      opt.textContent = `${c.name} (${c.code})`;
      countrySelect.appendChild(opt);
    });
  } catch (e) {
    console.error("Failed to load countries", e);
  }
}

countrySelect.addEventListener("change", loadLocations);

async function loadLocations() {
  const countryId = countrySelect.value ? Number(countrySelect.value) : null;
  locationList.innerHTML = '<li class="placeholder">Loading…</li>';
  try {
    state.locations = await api.locations(countryId);
    renderLocationList();
    plotLocations(state.locations, null, handleLocationClick);
  } catch (e) {
    locationList.innerHTML = `<li class="placeholder">Error: ${e.message}</li>`;
  }
}

function renderLocationList() {
  if (!state.locations.length) {
    locationList.innerHTML = '<li class="placeholder">No stations found.</li>';
    return;
  }
  locationList.innerHTML = state.locations
    .map(
      (loc) => `
      <li data-id="${loc.id}">
        <div class="loc-name">${loc.name}</div>
        <div class="loc-meta">${loc.locality || ""}${loc.locality && loc.country ? " · " : ""}${loc.country || ""} · ${loc.sensors_count} sensor(s)</div>
      </li>`
    )
    .join("");
  locationList.querySelectorAll("li").forEach((li) => {
    li.addEventListener("click", () => {
      const loc = state.locations.find((l) => l.id === Number(li.dataset.id));
      if (loc) handleLocationClick(loc);
    });
  });
}

async function handleLocationClick(loc) {
  state.selectedLocation = loc;
  // Highlight list item
  locationList.querySelectorAll("li").forEach((li) => {
    li.classList.toggle("active", Number(li.dataset.id) === loc.id);
  });
  plotLocations(state.locations, loc.id, handleLocationClick);
  if (loc.coordinates) flyTo(loc.coordinates.latitude, loc.coordinates.longitude);
  // Load sensors
  sensorSelect.innerHTML = '<option value="">Loading sensors…</option>';
  try {
    state.sensors = await api.sensors(loc.id);
    sensorSelect.innerHTML = state.sensors
      .map((s) => `<option value="${s.id}">${s.parameter} (${s.unit}) — #${s.id}</option>`)
      .join("");
    if (state.sensors.length) state.selectedSensor = state.sensors[0];
  } catch (e) {
    sensorSelect.innerHTML = '<option value="">Failed to load sensors</option>';
  }
}

sensorSelect.addEventListener("change", () => {
  const id = Number(sensorSelect.value);
  state.selectedSensor = state.sensors.find((s) => s.id === id) || null;
});

// ── Tabs ───────────────────────────────────────────────────────────────────
tabBtns.forEach((btn) => {
  btn.addEventListener("click", () => {
    tabBtns.forEach((b) => b.classList.remove("active"));
    panels.forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    $(`panel-${btn.dataset.tab}`).classList.add("active");
  });
});

// ── Analysis ───────────────────────────────────────────────────────────────
analyseBtn.addEventListener("click", runAnalysis);

async function runAnalysis() {
  if (!state.selectedSensor) return alert("Select a station and sensor first.");
  const from = dateFrom.value + "T00:00:00Z";
  const to = dateTo.value + "T23:59:59Z";
  const sid = state.selectedSensor.id;
  analyseBtn.disabled = true;
  analyseBtn.textContent = "Loading…";

  try {
    const [pipeStats, daily, hourly, weekday, anomalies] = await Promise.all([
      api.pipeline(sid, from, to),
      api.daily(sid, from, to),
      api.hourly(sid, from, to),
      api.weekday(sid, from, to),
      api.anomalies(sid, from, to),
    ]);
    renderPipeline(pipeStats);
    renderOverview(pipeStats);
    renderDaily(daily);
    renderHourly(hourly);
    renderWeekday(weekday);
    renderAnomalies(anomalies);
  } catch (e) {
    alert(`Analysis failed: ${e.message}`);
  } finally {
    analyseBtn.disabled = false;
    analyseBtn.textContent = "Run Analysis";
  }
}

// ── Render helpers ─────────────────────────────────────────────────────────
function renderPipeline(stats) {
  $("pipe-ingest").className = "pipe-step done";
  $("pipe-clean").className = "pipe-step done";
  $("pipe-enrich").className = "pipe-step done";
  $("pipe-analyse").className = "pipe-step done";
  $("pipe-summary").innerHTML =
    `<b>${stats.cleaned_records}</b> / ${stats.total_records} records retained ` +
    `(${stats.dropped_records} dropped) · ` +
    `Parameters: ${stats.parameters.join(", ")} · ` +
    `Range: ${stats.date_range.from?.slice(0, 10)} → ${stats.date_range.to?.slice(0, 10)}`;
}

function renderOverview(stats) {
  const grid = $("stat-grid");
  grid.innerHTML = stats.parameters
    .map(
      (p) => `
      <div class="stat-item"><div class="label">Mean ${p}</div><div class="value">${stats.mean[p] ?? "—"}</div></div>
      <div class="stat-item"><div class="label">Std ${p}</div><div class="value">${stats.std[p] ?? "—"}</div></div>
      <div class="stat-item"><div class="label">Min ${p}</div><div class="value">${stats.min[p] ?? "—"}</div></div>
      <div class="stat-item"><div class="label">Max ${p}</div><div class="value">${stats.max[p] ?? "—"}</div></div>
      <div class="stat-item"><div class="label">P50 ${p}</div><div class="value">${stats.percentiles[p]?.p50 ?? "—"}</div></div>
      <div class="stat-item"><div class="label">P95 ${p}</div><div class="value">${stats.percentiles[p]?.p95 ?? "—"}</div></div>`
    )
    .join("");
}

function renderAnomalies(anomalies) {
  const tbody = $("anomaly-tbody");
  if (!anomalies.length) {
    tbody.innerHTML = '<tr><td colspan="5" style="text-align:center;color:#7a80a0">No anomalies detected.</td></tr>';
    return;
  }
  tbody.innerHTML = anomalies
    .slice(0, 100)
    .map(
      (a) =>
        `<tr>
          <td>${a.datetime?.slice(0, 19).replace("T", " ")}</td>
          <td>${a.parameter}</td>
          <td>${a.value}</td>
          <td>${a.unit}</td>
          <td class="${a.z_score > 3.5 ? "z-high" : ""}">${a.z_score}</td>
        </tr>`
    )
    .join("");
}

function setDefaultDates() {
  const today = new Date();
  const past = new Date();
  past.setDate(today.getDate() - 30);
  dateTo.value = today.toISOString().slice(0, 10);
  dateFrom.value = past.toISOString().slice(0, 10);
}
