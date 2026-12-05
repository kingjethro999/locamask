"use strict";
// Demo: show what navigator.geolocation returns (masked when the
// LocaMask extension is loaded + enabled), and how far that is from the
// school-gate preset shown in the project brief.
var REFERENCE = { latitude: 8.84979, longitude: 7.87825, label: "school gate preset" };

function haversineKm(aLat, aLon, bLat, bLon) {
  var R = 6371.0088, toRad = Math.PI / 180;
  var dLat = (bLat - aLat) * toRad, dLon = (bLon - aLon) * toRad;
  var h = Math.sin(dLat / 2) * Math.sin(dLat / 2) +
          Math.cos(aLat * toRad) * Math.cos(bLat * toRad) * Math.sin(dLon / 2) * Math.sin(dLon / 2);
  return 2 * R * Math.asin(Math.min(1, Math.sqrt(h)));
}

function setText(id, text) { document.getElementById(id).textContent = text; }
var watchId = null;

function showPosition(pos) {
  var c = pos.coords;
  setText("latitude", c.latitude.toFixed(5) + "°");
  setText("longitude", c.longitude.toFixed(5) + "°");
  setText("accuracy", Math.round(c.accuracy) + " m");
  setText("timestamp", new Date(pos.timestamp).toISOString());
  var d = haversineKm(REFERENCE.latitude, REFERENCE.longitude, c.latitude, c.longitude);
  setText("distance", d.toFixed(2) + " km from " + REFERENCE.label);
  setText("status", "Got a position. If this matches a preset you set in the extension, the mask is working.");
}
function showError(err) {
  setText("status", "Geolocation error " + err.code + ": " + err.message +
                     " (allow location for this page, and reload after toggling the extension).");
}

document.getElementById("once").addEventListener("click", function () {
  if (!navigator.geolocation) return setText("status", "This browser has no geolocation API.");
  navigator.geolocation.getCurrentPosition(showPosition, showError, { enableHighAccuracy: true, timeout: 10000 });
});
document.getElementById("watch").addEventListener("click", function () {
  if (!navigator.geolocation) return setText("status", "This browser has no geolocation API.");
  watchId = navigator.geolocation.watchPosition(showPosition, showError, { enableHighAccuracy: true });
  document.getElementById("watch").disabled = true;
  document.getElementById("stop").disabled = false;
  setText("status", "Watching… change the preset in the extension popup, then reload this page.");
});
document.getElementById("stop").addEventListener("click", function () {
  if (watchId !== null && navigator.geolocation) navigator.geolocation.clearWatch(watchId);
  watchId = null;
  document.getElementById("watch").disabled = false;
  document.getElementById("stop").disabled = true;
  setText("status", "Stopped watching.");
});
