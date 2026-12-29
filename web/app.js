// The page doesn't know where the API is: it comes from the address, ?api=http://...
const API_URL = (new URLSearchParams(location.search).get("api") || "").replace(/\/$/, "");
const SERBIA_CENTER = [44.0165, 21.0059];

const status = document.querySelector("#status");

// The map of Serbia, with OpenStreetMap tiles. The markers go into one group, so they are easy to clear.
const map = L.map("map").setView(SERBIA_CENTER, 7);
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
  attribution: "&copy; OpenStreetMap contributors",
}).addTo(map);
const markers = L.layerGroup().addTo(map);

const markerClassFor = (charger) =>
  charger.isRecentlyVerified === undefined || charger.isRecentlyVerified === null
    ? "marker-unknown"
    : charger.isRecentlyVerified
      ? "marker-verified"
      : "marker-unverified";

const iconFor = (charger) =>
  L.divIcon({
    className: "",
    html: `<span class="charger-marker ${markerClassFor(charger)}"></span>`,
    iconSize: [24, 24],
    iconAnchor: [12, 12],
    popupAnchor: [0, -12],
  });

const legend = L.control({ position: "bottomright" });
legend.onAdd = () => {
  const div = document.createElement("div");
  div.className = "map-legend";
  const title = document.createElement("strong");
  title.textContent = "Verifikovan?";
  div.append(title);
  const rows = [
    ["marker-verified", "Da"],
    ["marker-unverified", "Ne"],
    ["marker-unknown", "N/A"],
  ];
  for (const [markerClass, label] of rows) {
    const row = document.createElement("div");
    row.className = "legend-row";
    const swatch = document.createElement("span");
    swatch.className = `legend-swatch ${markerClass}`;
    row.append(swatch, document.createTextNode(label));
    div.append(row);
  }
  return div;
};
legend.addTo(map);

const orNA = (value) => (value === undefined || value === null || value === "" ? "N/A" : value);

// The popup for one charger. Built with textContent, not innerHTML: the text comes from OCM.
const popupFor = (charger) => {
  const popup = document.createElement("div");

  const title = document.createElement("strong");
  title.textContent = orNA(charger.title);
  popup.append(title);

  const verified =
    charger.isRecentlyVerified === undefined || charger.isRecentlyVerified === null
      ? "N/A"
      : charger.isRecentlyVerified
        ? "Da"
        : "Ne";

  const rows = [
    ["Adresa", orNA(charger.addressLine1)],
    ["Grad", orNA(charger.townRaw || charger.town)],
    ["Poštanski broj", orNA(charger.postcode)],
    ["Broj priključaka", orNA(charger.numberOfPoints)],
    ["Verifikovan", verified],
    ["ID punjača", orNA(charger.chargerId)],
  ];
  for (const [label, value] of rows) {
    const line = document.createElement("p");
    line.style.margin = "0.25rem 0";
    const name = document.createElement("strong");
    name.textContent = `${label}: `;
    line.append(name, document.createTextNode(String(value)));
    popup.append(line);
  }
  return popup;
};

// "Prikazano 1 punjač" / "Prikazano 28 punjača"
const chargerWord = (count) => (count === 1 ? "punjač" : "punjača");

const showChargers = (data) => {
  markers.clearLayers();
  const points = [];

  for (const charger of data.chargers || []) {
    const latitude = Number(charger.latitude);
    const longitude = Number(charger.longitude);
    if (!Number.isFinite(latitude) || !Number.isFinite(longitude)) {
      continue;
    }
    points.push([latitude, longitude]);
    L.marker([latitude, longitude], { icon: iconFor(charger) }).bindPopup(popupFor(charger)).addTo(markers);
  }

  status.textContent = `Prikazano ${points.length} ${chargerWord(points.length)}`;
  if (points.length === 1) {
    map.setView(points[0], 13);
  } else if (points.length > 1) {
    map.fitBounds(L.latLngBounds(points).pad(0.1));
  } else {
    map.setView(SERBIA_CENTER, 7);
  }
};

const loadChargers = async (town) => {
  town = (town || "").trim();
  if (!API_URL) {
    status.textContent = "Dodaj ?api=<URL iz npm run url> na kraj adrese stranice.";
    return;
  }
  status.textContent = "Učitavanje...";
  const url = town ? `${API_URL}/chargers?town=${encodeURIComponent(town)}` : `${API_URL}/chargers`;
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`API je vratio ${response.status}: ${await response.text()}`);
  }
  showChargers(await response.json());
};

const loadAndShow = (town) =>
  loadChargers(town).catch((error) => {
    status.textContent = `Greška: ${error.message}. Detalji su u konzoli browsera.`;
  });

document.querySelector("#search").addEventListener("submit", (event) => {
  event.preventDefault();
  loadAndShow(document.querySelector("#town").value);
});

document.querySelector("#allSerbia").addEventListener("click", () => {
  document.querySelector("#town").value = "";
  loadAndShow("");
});

if (API_URL) {
  loadAndShow(document.querySelector("#town").value);
} else {
  status.textContent = "Dodaj ?api=<URL iz npm run url> na kraj adrese stranice.";
}
