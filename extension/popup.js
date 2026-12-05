"use strict";
// Built-in presets mirror locamask/profiles.py BUILTIN_PROFILES.
var PRESETS = [
  { name: "school-gate", latitude: 8.84979, longitude: 7.87825 },
  { name: "brothers-school", latitude: 8.95533, longitude: 7.70401 },
  { name: "abuja", latitude: 9.07648, longitude: 7.39857 },
  { name: "lagos", latitude: 6.52438, longitude: 3.37921 }
];
var DEFAULTS = { enabled: false, latitude: 8.84979, longitude: 7.87825, accuracy_m: 25, profile_name: "school-gate" };

var els = {
  enabled: document.getElementById("enabled"),
  preset: document.getElementById("preset"),
  latitude: document.getElementById("latitude"),
  longitude: document.getElementById("longitude"),
  accuracy: document.getElementById("accuracy"),
  error: document.getElementById("error"),
  status: document.getElementById("status"),
  save: document.getElementById("save")
};

PRESETS.forEach(function (p) {
  var opt = document.createElement("option");
  opt.value = p.name;
  opt.textContent = p.name + " (" + p.latitude.toFixed(5) + ", " + p.longitude.toFixed(5) + ")";
  els.preset.appendChild(opt);
});

function showError(msg) { els.error.textContent = msg || ""; els.status.textContent = ""; }

function load() {
  chrome.storage.local.get(DEFAULTS, function (cfg) {
    els.enabled.checked = !!cfg.enabled;
    els.latitude.value = cfg.latitude;
    els.longitude.value = cfg.longitude;
    els.accuracy.value = cfg.accuracy_m;
    els.preset.value = cfg.profile_name || "";
    els.status.textContent = cfg.enabled ? "Mask ON — reload tabs to apply." : "Mask OFF — real location passes through.";
  });
}

els.preset.addEventListener("change", function () {
  var p = PRESETS.filter(function (x) { return x.name === els.preset.value; })[0];
  if (p) { els.latitude.value = p.latitude; els.longitude.value = p.longitude; }
});

els.save.addEventListener("click", function () {
  var lat = parseFloat(els.latitude.value);
  var lon = parseFloat(els.longitude.value);
  var acc = parseFloat(els.accuracy.value);
  if (!isFinite(lat) || lat < -90 || lat > 90) return showError("Latitude must be between -90 and 90.");
  if (!isFinite(lon) || lon < -180 || lon > 180) return showError("Longitude must be between -180 and 180.");
  if (!isFinite(acc) || acc < 0) return showError("Accuracy must be 0 or more.");
  showError("");
  chrome.storage.local.set({
    enabled: els.enabled.checked,
    latitude: lat, longitude: lon, accuracy_m: acc,
    profile_name: els.preset.value || "custom"
  }, function () {
    els.status.textContent = (els.enabled.checked ? "Saved — mask ON at " : "Saved — mask OFF. ") + lat + ", " + lon + ". Reload tabs.";
  });
});

load();
