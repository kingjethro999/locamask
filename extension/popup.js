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
  save: document.getElementById("save"),
  sync: document.getElementById("sync")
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
    var known = PRESETS.some(function (x) { return x.name === cfg.profile_name; });
    if (!known && cfg.profile_name) {
      var opt = document.createElement("option");
      opt.value = cfg.profile_name; opt.textContent = cfg.profile_name;
      els.preset.appendChild(opt);
    }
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

els.sync.addEventListener("click", function () {
  showError("");
  els.status.textContent = "Syncing from CLI… (run `locamask serve` in a terminal)";
  var ctrl = new AbortController();
  var timer = setTimeout(function () { ctrl.abort(); }, 2500);
  fetch("http://127.0.0.1:8765/location", { signal: ctrl.signal, cache: "no-store" })
    .then(function (r) { if (!r.ok) throw new Error("bad response"); return r.json(); })
    .then(function (j) {
      clearTimeout(timer);
      var lat = Number(j.latitude), lon = Number(j.longitude);
      if (!isFinite(lat) || !isFinite(lon)) throw new Error("CLI has no location set yet (try `locamask set LAT LON`)");
      var acc = typeof j.accuracy_m === "number" ? j.accuracy_m : 25;
      els.enabled.checked = !!j.enabled;
      els.latitude.value = lat; els.longitude.value = lon; els.accuracy.value = acc;
      if (j.profile_name) els.preset.value = j.profile_name;
      chrome.storage.local.set({
        enabled: els.enabled.checked, latitude: lat, longitude: lon,
        accuracy_m: acc, profile_name: j.profile_name || "cli"
      }, function () {
        els.status.textContent = "Synced from CLI: " + lat + ", " + lon + " (mask " + (els.enabled.checked ? "ON" : "OFF") + "). Reload tabs.";
      });
    })
    .catch(function () {
      clearTimeout(timer);
      showError("Could not reach the CLI server on 127.0.0.1:8765. Run `locamask serve` in a terminal, then sync again.");
    });
});


// Custom stepper buttons: instant press feedback, hold-to-repeat after 380ms.
function stepFieldValue(btn) {
  var el = document.getElementById(btn.dataset.target);
  if (!el) return;
  var step = parseFloat(btn.dataset.step), min = parseFloat(btn.dataset.min),
      max = parseFloat(btn.dataset.max), dec = parseInt(btn.dataset.decimals || "0", 10);
  var v = parseFloat(el.value);
  if (!isFinite(v)) v = 0;
  v = Math.min(max, Math.max(min, +(v + step).toFixed(dec + 2)));
  el.value = v.toFixed(dec);
}
document.querySelectorAll(".step-btn").forEach(function (btn) {
  var holdTimer = null, repeatTimer = null, pointerUsed = false;
  function stop() {
    if (holdTimer) clearTimeout(holdTimer);
    if (repeatTimer) clearInterval(repeatTimer);
    holdTimer = repeatTimer = null;
  }
  btn.addEventListener("pointerdown", function () {
    pointerUsed = true; stepFieldValue(btn);
    holdTimer = setTimeout(function () { repeatTimer = setInterval(function () { stepFieldValue(btn); }, 80); }, 380);
  });
  btn.addEventListener("pointerup", stop);
  btn.addEventListener("pointerleave", stop);
  btn.addEventListener("pointercancel", stop);
  btn.addEventListener("click", function () {
    if (pointerUsed) { pointerUsed = false; return; }  // keyboard activation
    stepFieldValue(btn);
  });
});

load();
