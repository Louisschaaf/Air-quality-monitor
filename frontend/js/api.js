const BASE = "/api";

async function apiFetch(path) {
  const res = await fetch(BASE + path);
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `HTTP ${res.status}`);
  }
  return res.json();
}

export const api = {
  countries: () => apiFetch("/locations/countries"),
  locations: (countryId, page = 1) =>
    apiFetch(`/locations?${countryId ? `country_id=${countryId}&` : ""}limit=100&page=${page}`),
  sensors: (locationId) => apiFetch(`/locations/${locationId}/sensors`),
  pipeline: (sensorId, from, to) =>
    apiFetch(`/measurements/${sensorId}/pipeline?date_from=${from}&date_to=${to}&limit=1000`),
  daily: (sensorId, from, to) =>
    apiFetch(`/analysis/${sensorId}/daily?date_from=${from}&date_to=${to}&limit=1000`),
  hourly: (sensorId, from, to) =>
    apiFetch(`/analysis/${sensorId}/hourly?date_from=${from}&date_to=${to}&limit=1000`),
  weekday: (sensorId, from, to) =>
    apiFetch(`/analysis/${sensorId}/weekday?date_from=${from}&date_to=${to}&limit=1000`),
  anomalies: (sensorId, from, to) =>
    apiFetch(`/analysis/${sensorId}/anomalies?date_from=${from}&date_to=${to}&limit=1000`),
};
