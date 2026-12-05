// LocaMask content script (isolated world): read settings, inject page.js
// into the page world with the config attached. Runs at document_start.
(function () {
  "use strict";
  var DEFAULTS = { enabled: false, latitude: 8.84979, longitude: 7.87825, accuracy_m: 25, profile_name: "school-gate" };
  chrome.storage.local.get(DEFAULTS, function (cfg) {
    if (chrome.runtime.lastError) return;
    fetch(chrome.runtime.getURL("page.js"))
      .then(function (r) { return r.text(); })
      .then(function (code) {
        var script = document.createElement("script");
        script.textContent = "window.__LOCAMASK__ = " + JSON.stringify(cfg) + ";\n" + code;
        (document.documentElement || document.head || document.body).appendChild(script);
        script.remove();
      })
      .catch(function () { /* page.js unavailable: leave geolocation untouched */ });
  });
})();
