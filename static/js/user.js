/**
 * user.js — JavaScript for the citizen complaint form
 *
 * Features:
 *  1. Show a preview when an image is selected
 *  2. Detect the user's GPS location using the browser's Geolocation API
 *  3. Show the detected location on a small Leaflet.js map
 */

// ── 1. Image Preview ──────────────────────────────────────────
const imageInput    = document.getElementById("image");
const imagePreview  = document.getElementById("imagePreview");
const fileNameDisplay = document.getElementById("fileNameDisplay");

imageInput.addEventListener("change", function () {
  const file = this.files[0];
  if (file) {
    // Update the filename display
    fileNameDisplay.textContent = file.name;

    // Show image preview using FileReader
    const reader = new FileReader();
    reader.onload = function (e) {
      imagePreview.src = e.target.result;
      imagePreview.classList.remove("hidden");
    };
    reader.readAsDataURL(file);
  }
});


// ── 2. Geolocation ────────────────────────────────────────────
const getLocationBtn  = document.getElementById("getLocationBtn");
const locationStatus  = document.getElementById("locationStatus");
const latInput        = document.getElementById("latitude");
const lonInput        = document.getElementById("longitude");
const locationMapDiv  = document.getElementById("locationMap");

let locationMap = null;  // Will hold the Leaflet map instance

getLocationBtn.addEventListener("click", function () {
  // Check if the browser supports Geolocation
  if (!navigator.geolocation) {
    locationStatus.textContent = "❌ Geolocation not supported by your browser.";
    locationStatus.style.color = "#D63C3C";
    return;
  }

  locationStatus.textContent = "⏳ Detecting location...";
  locationStatus.style.color = "#E8A820";

  // Ask the browser for the user's current position
  navigator.geolocation.getCurrentPosition(
    function (position) {
      const lat = position.coords.latitude;
      const lon = position.coords.longitude;

      // Save to hidden inputs so they're submitted with the form
      latInput.value = lat;
      lonInput.value = lon;

      // Update status text
      locationStatus.textContent = `✅ Location captured (${lat.toFixed(5)}, ${lon.toFixed(5)})`;
      locationStatus.style.color = "#2D9E6B";

      // Show the map and plot the pin
      locationMapDiv.classList.remove("hidden");
      showLocationMap(lat, lon);
    },
    function (error) {
      // Handle different error types
      let msg = "❌ Could not detect location.";
      if (error.code === error.PERMISSION_DENIED)    msg = "❌ Location permission denied.";
      if (error.code === error.POSITION_UNAVAILABLE) msg = "❌ Location unavailable.";
      if (error.code === error.TIMEOUT)              msg = "❌ Location request timed out.";

      locationStatus.textContent = msg;
      locationStatus.style.color = "#D63C3C";
    },
    { timeout: 10000 }  // Give up after 10 seconds
  );
});


/**
 * showLocationMap(lat, lon)
 * Renders a small Leaflet map with a pin at the given coordinates.
 */
function showLocationMap(lat, lon) {
  // If a map already exists (e.g., user clicked button twice), remove it first
  if (locationMap !== null) {
    locationMap.remove();
    locationMap = null;
  }

  // Create a new Leaflet map inside the div
  locationMap = L.map("locationMap").setView([lat, lon], 16);

  // Add OpenStreetMap tile layer
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: "© OpenStreetMap contributors"
  }).addTo(locationMap);

  // Add a marker at the detected location
  L.marker([lat, lon])
    .addTo(locationMap)
    .bindPopup("📍 Your reported location")
    .openPopup();
}
