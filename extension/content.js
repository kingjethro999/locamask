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

  // Ask the background (privileged context) for the config: it fetches the
  // CLI server itself (loopback fetch from this HTTPS-page content script is
  // blocked as mixed content in Chromium) and falls back to popup storage.
  // CLI_URL above documents the endpoint; the fetch lives in background.js.
  function fetchCliConfig(timeoutMs) {
    return new Promise(function (resolve) {
      var settled = false;
      var timer = setTimeout(function () { if (!settled) { settled = true; resolve(null); } }, timeoutMs + 500);
      try {
        chrome.runtime.sendMessage({ type: "locamask-get-config" }, function (resp) {
          clearTimeout(timer);
          if (settled) return;
          settled = true;
          if (chrome.runtime.lastError || !resp || typeof resp.latitude !== "number") resolve(null);
          else resolve(resp);
        });
      } catch (e) {
        clearTimeout(timer);
        if (!settled) { settled = true; resolve(null); }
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

  // Live config element: page.js re-reads this on every geolocation call,
  // so CLI/popup toggles apply to already-open tabs WITHOUT reload.
  function upsertConfigEl(cfg) {
    try {
      var el = document.getElementById("__locamask_config__");
      if (!el) {
        el = document.createElement("script");
        el.type = "application/json";
        el.id = "__locamask_config__";
        (document.head || document.documentElement).appendChild(el);
      }
      el.textContent = JSON.stringify(cfg);
    } catch (e) { /* page.js falls back to its load-time config */ }
  }

  function resolveAndApply(stored) {
    return fetchCliConfig(700).then(function (cliCfg) {
      var cfg = cliCfg || stored;
      upsertConfigEl(cfg);
      return cfg;
    });
  }

  chrome.storage.local.get(DEFAULTS, function (stored) {
    if (chrome.runtime.lastError) return;
    fetchCliConfig(700).then(function (cliCfg) {
      var cfg = cliCfg || stored;
      upsertConfigEl(cfg);
      inject(cfg);
      // Popup toggles/saves -> update live tabs immediately.
      chrome.storage.onChanged.addListener(function (changes, area) {
        if (area !== "local") return;
        var keys = ["enabled", "latitude", "longitude", "accuracy_m", "profile_name"];
        var relevant = Object.keys(changes).some(function (k) { return keys.indexOf(k) >= 0; });
        if (!relevant) return;
        chrome.storage.local.get(DEFAULTS, function (s2) {
          if (!chrome.runtime.lastError) resolveAndApply(s2);
        });
      });
      // CLI toggles while `locamask serve` runs -> pick up within ~2s.
      setInterval(function () {
        fetchCliConfig(700).then(function (cli2) { if (cli2) upsertConfigEl(cli2); });
      }, 2000);
    });
  });
})();
