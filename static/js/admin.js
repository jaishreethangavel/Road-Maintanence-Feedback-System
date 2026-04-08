/**
 * admin.js — JavaScript for the admin dashboard
 *
 * Features:
 *  1. Initialize Leaflet maps for each complaint card that has location data
 *  2. Update complaint status via AJAX (no page reload)
 *  3. Lightbox for full-size image viewing
 */

// ── 1. Initialize all complaint maps on page load ─────────────
document.addEventListener("DOMContentLoaded", function () {
  // Find all elements with class "card-map" (one per complaint with a location)
  const mapDivs = document.querySelectorAll(".card-map");

  mapDivs.forEach(function (div) {
    const lat = parseFloat(div.getAttribute("data-lat"));
    const lon = parseFloat(div.getAttribute("data-lon"));

    // Skip if invalid coordinates
    if (isNaN(lat) || isNaN(lon)) return;

    // Create a Leaflet map in this div
    const map = L.map(div.id, {
      center: [lat, lon],
      zoom: 15,
      zoomControl: true,
      scrollWheelZoom: false  // Prevents accidental zoom while scrolling the page
    });

    // Add OpenStreetMap tiles
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "© OpenStreetMap"
    }).addTo(map);

    // Add marker
    L.marker([lat, lon])
      .addTo(map)
      .bindPopup("📍 Reported location")
      .openPopup();
  });
});


// ── 2. Update Status via AJAX ─────────────────────────────────
/**
 * updateStatus(complaintId)
 * Sends a POST request to update the complaint's status without a page reload.
 * Called when admin clicks the "Save" button.
 */
function updateStatus(complaintId) {
  const selectEl = document.getElementById("status-" + complaintId);
  const msgEl    = document.getElementById("msg-" + complaintId);
  const badgeEl  = document.getElementById("badge-" + complaintId);
  const newStatus = selectEl.value;

  // Build form data for the POST request
  const formData = new FormData();
  formData.append("status", newStatus);

  // Show loading state
  msgEl.textContent = "Saving...";
  msgEl.style.color = "#6B7794";

  // Send the request using the Fetch API
  fetch("/admin/update_status/" + complaintId, {
    method: "POST",
    body: formData
  })
  .then(function (response) {
    return response.json();
  })
  .then(function (data) {
    if (data.success) {
      // Success: update the badge and show confirmation
      msgEl.textContent = "✅ Saved!";
      msgEl.style.color = "#2D9E6B";

      // Update the status badge text and class
      const statusIcons = {
        "Pending":     "⏳",
        "In Progress": "🔧",
        "Resolved":    "✅"
      };
      const statusClasses = {
        "Pending":     "status-pending",
        "In Progress": "status-in-progress",
        "Resolved":    "status-resolved"
      };

      badgeEl.textContent = statusIcons[newStatus] + " " + newStatus;
      badgeEl.className   = "status-badge " + statusClasses[newStatus];

      // Clear the message after 3 seconds
      setTimeout(function () {
        msgEl.textContent = "";
      }, 3000);

    } else {
      msgEl.textContent = "❌ Failed to save.";
      msgEl.style.color = "#D63C3C";
    }
  })
  .catch(function (err) {
    console.error("Error updating status:", err);
    msgEl.textContent = "❌ Network error.";
    msgEl.style.color = "#D63C3C";
  });
}


// ── 3. Lightbox for Image Zoom ────────────────────────────────
/**
 * openLightbox(src)
 * Shows the image fullscreen when clicked.
 */
function openLightbox(src) {
  const lightbox = document.getElementById("lightbox");
  const img      = document.getElementById("lightboxImg");
  img.src        = src;
  lightbox.classList.add("active");
}

function closeLightbox() {
  document.getElementById("lightbox").classList.remove("active");
}

// Also close lightbox on Escape key
document.addEventListener("keydown", function (e) {
  if (e.key === "Escape") closeLightbox();
});
