let map, markersLayer;

export function initMap(onLocationClick) {
  map = L.map("map").setView([20, 0], 2);
  L.tileLayer("https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png", {
    attribution: "© OpenStreetMap contributors © CARTO",
    subdomains: "abcd",
    maxZoom: 19,
  }).addTo(map);
  markersLayer = L.layerGroup().addTo(map);
  return map;
}

export function plotLocations(locations, selectedId, onLocationClick) {
  markersLayer.clearLayers();
  locations.forEach((loc) => {
    if (!loc.coordinates) return;
    const { latitude, longitude } = loc.coordinates;
    const isSelected = loc.id === selectedId;
    const marker = L.circleMarker([latitude, longitude], {
      radius: isSelected ? 9 : 6,
      fillColor: isSelected ? "#4f8ef7" : "#34d399",
      color: isSelected ? "#fff" : "transparent",
      weight: isSelected ? 2 : 0,
      fillOpacity: 0.85,
    });
    marker.bindTooltip(`<b>${loc.name}</b><br>${loc.locality || ""} ${loc.country || ""}`, {
      className: "leaflet-tooltip-dark",
    });
    marker.on("click", () => onLocationClick(loc));
    marker.addTo(markersLayer);
  });
}

export function flyTo(lat, lng) {
  map.flyTo([lat, lng], 10, { duration: 1.2 });
}
