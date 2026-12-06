// LocaMask content script (isolated world): resolve the active config, then
// inject page.js into the page world. Runs at document_start.
//
// Config resolution (this used to be storage-only, which meant CLI `set`
// had no effect in the browser):
//   1. Try the CLI's localhost server (http://127.0.0.1:8765/location) with a
//      short timeout. If it answers with coordinates, the CLI is the source
//      of truth (its enabled flag included) — `locamask set …` just works.
//   2. Otherwise fall back to popup settings in chrome.storage.local.
(function () {
  "use strict";
  var DEFAULTS = { enabled: false, latitude: 8.84979, longitude: 7.87825, accuracy_m: 25, profile_name: "school-gate" };
  var CLI_URL = "http://127.0.0.1:8765/location";

  function fetchCliConfig(timeoutMs) {
    return new Promise(function (resolve) {
      try {
        var ctrl = new AbortController();
        var timer = setTimeout(function () { ctrl.abort(); resolve(null); }, timeoutMs);
        fetch(CLI_URL, { signal: ctrl.signal, cache: "no-store" })
          .then(function (r) { clearTimeout(timer); return r.ok ? r.json() : null; })
          .then(function (j) {
            clearTimeout(timer);
            if (j && typeof j.latitude === "number" && typeof j.longitude === "number") {
              resolve({
                enabled: !!j.enabled,
                latitude: j.latitude,
                longitude: j.longitude,
                accuracy_m: typeof j.accuracy_m === "number" ? j.accuracy_m : 25,
                profile_name: j.profile_name || "cli"
              });
            } else {
              resolve(null);
            }
          })
          .catch(function () { clearTimeout(timer); resolve(null); });
      } catch (e) {
        resolve(null);
      }
    });
  }

  // Injection cascade (strict-CSP sites block inline <script> text):
  //   1. External <script src=chrome-extension://…/page.js> — allowed whenever
  //      the page CSP lists the extension origin (config rides in dataset,
  //      so nothing inline executes).
  //   2. Background-driven scripting.executeScript(world:"MAIN") — privileged
  //      extension API, not subject to page CSP.
  //   3. Inline <script> text — fallback for pages without CSP.
  function injectInline(cfg, code) {
    var script = document.createElement("script");
    script.textContent = "window.__LOCAMASK__ = " + JSON.stringify(cfg) + ";\n" + code;
    (document.documentElement || document.head || document.body).appendChild(script);
    script.remove();
  }

  function injectExternal(cfg) {
    return new Promise(function (resolve) {
      try {
        var s = document.createElement("script");
        s.src = chrome.runtime.getURL("page.js");
        s.dataset.locamaskConfig = JSON.stringify(cfg);
        s.onload = function () { s.remove(); resolve(true); };
        s.onerror = function () { s.remove(); resolve(false); };
        (document.documentElement || document.head || document.body).appendChild(s);
      } catch (e) { resolve(false); }
    });
  }

  function injectViaBackground(cfg) {
    return new Promise(function (resolve) {
      try {
        chrome.runtime.sendMessage({ type: "locamask-inject-main", cfg: cfg }, function (resp) {
          if (chrome.runtime.lastError) { resolve(false); return; }
          resolve(!!(resp && resp.ok));
        });
      } catch (e) { resolve(false); }
    });
  }

  function inject(cfg) {
    injectExternal(cfg).then(function (ok) {
      if (ok) return;
      return injectViaBackground(cfg).then(function (ok2) {
        if (ok2) return;
        return fetch(chrome.runtime.getURL("page.js"))
          .then(function (r) { return r.text(); })
          .then(function (code) { injectInline(cfg, code); })
          .catch(function () { /* leave geolocation untouched */ });
      });
    });
  }

  chrome.storage.local.get(DEFAULTS, function (stored) {
    if (chrome.runtime.lastError) return;
    fetchCliConfig(700).then(function (cliCfg) {
      inject(cliCfg || stored);
    });
  });
})();
