// LocaMask service worker: seed sensible defaults on first install only.
"use strict";
var DEFAULTS = { enabled: false, latitude: 8.84979, longitude: 7.87825, accuracy_m: 25, profile_name: "school-gate" };
chrome.runtime.onInstalled.addListener(function () {
  chrome.storage.local.get(null, function (all) {
    var missing = {};
    Object.keys(DEFAULTS).forEach(function (k) { if (!(k in all)) missing[k] = DEFAULTS[k]; });
    if (Object.keys(missing).length) chrome.storage.local.set(missing);
  });
});
