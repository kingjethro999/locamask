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
  presetButton: document.getElementById("presetButton"),
  presetButtonText: document.getElementById("presetButtonText"),
  presetList: document.getElementById("presetList"),
  presetDropdown: document.getElementById("presetDropdown"),
  latitude: document.getElementById("latitude"),
  longitude: document.getElementById("longitude"),
  accuracy: document.getElementById("accuracy"),
  error: document.getElementById("error"),
  status: document.getElementById("status"),
  save: document.getElementById("save"),
  sync: document.getElementById("sync"),
  newProfileName: document.getElementById("newProfileName"),
  saveProfile: document.getElementById("saveProfile"),
  deleteProfile: document.getElementById("deleteProfile")
};

var PROFILES_KEY = "locamask_profiles_v1";
var userProfiles = {};  // name -> {latitude, longitude, accuracy_m}; standalone (no CLI needed)
function allPresetOptions() {
  var names = Object.keys(userProfiles).filter(function (n) {
    return !PRESETS.some(function (b) { return b.name === n; });
  }).sort();
  return PRESETS.concat(names.map(function (n) {
    var v = userProfiles[n];
    return { name: n, latitude: v.latitude, longitude: v.longitude, accuracy_m: v.accuracy_m };
  }));
}
function normalizeProfiles(raw) {
  var out = {};
  if (raw && typeof raw === "object") {
    Object.keys(raw).forEach(function (name) {
      var v = raw[name];
      var lat = Number(v && v.latitude), lon = Number(v && v.longitude);
      var acc = Number(v && v.accuracy_m);
      if (isFinite(lat) && lat >= -90 && lat <= 90 && isFinite(lon) && lon >= -180 && lon <= 180) {
        out[name] = { latitude: lat, longitude: lon, accuracy_m: isFinite(acc) && acc >= 0 ? acc : 25 };
      }
    });
  }
  return out;
}
var currentPreset = "";
function makeCheckIcon() {
  var svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("class", "preset-check");
  svg.setAttribute("viewBox", "0 0 12 12");
  svg.setAttribute("width", "14"); svg.setAttribute("height", "14");
  svg.setAttribute("aria-hidden", "true");
  var path = document.createElementNS("http://www.w3.org/2000/svg", "path");
  path.setAttribute("d", "M2 6.5 4.8 9 10 3");
  path.setAttribute("fill", "none");
  path.setAttribute("stroke", "currentColor");
  path.setAttribute("stroke-width", "1.8");
  path.setAttribute("stroke-linecap", "round");
  path.setAttribute("stroke-linejoin", "round");
  svg.appendChild(path);
  return svg;
}

function renderPresetOptions() {
  els.presetList.textContent = "";
  allPresetOptions().forEach(function (p) {
    var li = document.createElement("li");
    li.setAttribute("role", "presentation");
    var b = document.createElement("button");
    b.type = "button"; b.className = "preset-option"; b.setAttribute("role", "option");
    b.dataset.value = p.name;
    b.setAttribute("aria-selected", p.name === currentPreset ? "true" : "false");
    var nameSpan = document.createElement("span");
    nameSpan.className = "preset-name"; nameSpan.textContent = p.name;
    var metaSpan = document.createElement("span");
    metaSpan.className = "preset-meta";
    metaSpan.textContent = typeof p.latitude === "number"
      ? "(" + p.latitude.toFixed(5) + ", " + p.longitude.toFixed(5) + ")" : "custom";
    b.appendChild(nameSpan); b.appendChild(metaSpan); b.appendChild(makeCheckIcon());
    b.addEventListener("click", function () {
      setPreset(p.name, true);
      closePresetList(); els.presetButton.focus();
      persistFromFields();
    });
    li.appendChild(b); els.presetList.appendChild(li);
  });
}

function setPreset(name, applyCoords) {
  currentPreset = name || "";
  renderPresetOptions();
  els.deleteProfile.hidden = !userProfiles[currentPreset];
  els.presetButtonText.textContent = currentPreset || "Select preset";
  if (applyCoords) {
    var p = allPresetOptions().filter(function (x) { return x.name === currentPreset; })[0];
    if (p && typeof p.latitude === "number") { els.latitude.value = p.latitude; els.longitude.value = p.longitude; }
  }
}

function closePresetList() {
  els.presetList.hidden = true;
  els.presetButton.setAttribute("aria-expanded", "false");
}
els.presetButton.addEventListener("click", function () {
  var open = els.presetList.hidden;
  els.presetList.hidden = !open;
  els.presetButton.setAttribute("aria-expanded", String(open));
});
document.addEventListener("click", function (e) {
  if (!els.presetDropdown.contains(e.target)) closePresetList();
});
document.addEventListener("keydown", function (e) {
  if (e.key === "Escape" && !els.presetList.hidden) { closePresetList(); els.presetButton.focus(); }
});
renderPresetOptions();
setPreset("school-gate", false);

function showError(msg) { els.error.textContent = msg || ""; els.status.textContent = ""; }

function load() {
  var loadKeys = Object.assign({}, DEFAULTS);
  loadKeys[PROFILES_KEY] = {};
  chrome.storage.local.get(loadKeys, function (cfg) {
    userProfiles = normalizeProfiles(cfg[PROFILES_KEY]);
    els.enabled.checked = !!cfg.enabled;
    els.latitude.value = cfg.latitude;
    els.longitude.value = cfg.longitude;
    els.accuracy.value = cfg.accuracy_m;
    setPreset(cfg.profile_name || "", false);
    els.status.textContent = cfg.enabled ? "Mask ON. Changes apply to open tabs." : "Mask OFF. Your real location passes through.";
  });
}

function parseFields() {
  var lat = parseFloat(els.latitude.value);
  var lon = parseFloat(els.longitude.value);
  var acc = parseFloat(els.accuracy.value);
  if (!isFinite(lat) || lat < -90 || lat > 90) { showError("Latitude must be between -90 and 90."); return null; }
  if (!isFinite(lon) || lon < -180 || lon > 180) { showError("Longitude must be between -180 and 180."); return null; }
  if (!isFinite(acc) || acc < 0) { showError("Accuracy must be 0 or more."); return null; }
  showError("");
  return { latitude: lat, longitude: lon, accuracy_m: acc };
}

function persistFromFields() {
  var f = parseFields();
  if (!f) return false;
  var lat = f.latitude, lon = f.longitude, acc = f.accuracy_m;
  var payload = {
    enabled: els.enabled.checked,
    latitude: lat, longitude: lon, accuracy_m: acc,
    profile_name: currentPreset || "custom"
  };
  chrome.storage.local.set(payload, function () {
    els.status.textContent = (payload.enabled ? "Saved — mask ON at " : "Saved — mask OFF. ") + lat + ", " + lon + ".";
    // Write-through: keep the CLI state in step when the sync server runs,
    // so `locamask status` and the browser never disagree. Offline is fine:
    // popup storage (above) is the fallback the content script uses then.
    try {
      var ctrl = new AbortController();
      var timer = setTimeout(function () { ctrl.abort(); }, 1200);
      fetch("http://127.0.0.1:8765/location", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload), signal: ctrl.signal, cache: "no-store"
      }).then(function (r) {
        clearTimeout(timer);
        if (r.ok) els.status.textContent += " CLI synced.";
      }).catch(function () {
        clearTimeout(timer);
        els.status.textContent += " CLI offline (run `locamask serve` to sync).";
      });
    } catch (e) { /* storage save above already succeeded */ }
  });
  return true;
}

els.save.addEventListener("click", persistFromFields);

// The switch applies immediately: toggling it persists + syncs without
// needing the Save button first (reverts if the fields are invalid).
els.enabled.addEventListener("change", function () {
  if (!persistFromFields()) els.enabled.checked = !els.enabled.checked;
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
      setPreset(j.profile_name || "custom", false);
      chrome.storage.local.set({
        enabled: els.enabled.checked, latitude: lat, longitude: lon,
        accuracy_m: acc, profile_name: j.profile_name || "cli"
      }, function () {
        els.status.textContent = "Synced from CLI: " + lat + ", " + lon + " (mask " + (els.enabled.checked ? "ON" : "OFF") + ").";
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
  el.dispatchEvent(new Event("input", { bubbles: true }));
}

function markCustomIfEdited() {
  if (!currentPreset || !userProfiles[currentPreset] && !PRESETS.some(function (x) { return x.name === currentPreset; })) return;
  var p = allPresetOptions().filter(function (x) { return x.name === currentPreset; })[0];
  if (!p || typeof p.latitude !== "number") return;
  var lat = parseFloat(els.latitude.value), lon = parseFloat(els.longitude.value);
  var acc = parseFloat(els.accuracy.value);
  if (isFinite(lat) && isFinite(lon) && (lat !== p.latitude || lon !== p.longitude ||
      (typeof p.accuracy_m === "number" && isFinite(acc) && acc !== p.accuracy_m))) {
    setPreset("custom", false);
  }
}
[els.latitude, els.longitude, els.accuracy].forEach(function (el) {
  el.addEventListener("input", markCustomIfEdited);
});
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


els.saveProfile.addEventListener("click", function () {
  var name = els.newProfileName.value.trim();
  if (!name) return showError("Type a name for this profile first.");
  if (PRESETS.some(function (b) { return b.name === name; })) {
    return showError('"' + name + '" is a built-in preset. Choose a different name.');
  }
  var f = parseFields();
  if (!f) return;
  userProfiles[name] = f;
  var update = {}; update[PROFILES_KEY] = userProfiles;
  chrome.storage.local.set(update, function () {
    setPreset(name, false);
    els.newProfileName.value = "";
    showError("");
    els.status.textContent = 'Saved profile "' + name + '". It stays on this browser even without the CLI.';
  });
});

els.deleteProfile.addEventListener("click", function () {
  if (!userProfiles[currentPreset]) return;
  var name = currentPreset;
  delete userProfiles[name];
  var update = {}; update[PROFILES_KEY] = userProfiles;
  chrome.storage.local.set(update, function () {
    setPreset("custom", false);
    showError("");
    els.status.textContent = 'Deleted profile "' + name + '".';
  });
});

load();
