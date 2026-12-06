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

var api = typeof browser !== "undefined" ? browser : chrome;

// Config resolution for content scripts: fetch the CLI state HERE (privileged
// extension context — loopback fetch from an HTTPS page's content script is
// blocked as mixed content in Chromium), falling back to popup storage.
if (api.runtime && api.runtime.onMessage) {
  api.runtime.onMessage.addListener(function (msg, sender, sendResponse) {
    if (msg && msg.type === "locamask-get-config") {
      (async function () {
        try {
          var ctrl = new AbortController();
          var timer = setTimeout(function () { ctrl.abort(); }, 700);
          var r = await fetch("http://127.0.0.1:8765/location", { signal: ctrl.signal, cache: "no-store" });
          clearTimeout(timer);
          if (r.ok) {
            var j = await r.json();
            if (j && typeof j.latitude === "number" && typeof j.longitude === "number") {
              sendResponse({
                enabled: !!j.enabled, latitude: j.latitude, longitude: j.longitude,
                accuracy_m: typeof j.accuracy_m === "number" ? j.accuracy_m : 25,
                profile_name: j.profile_name || "cli"
              });
              return;
            }
          }
        } catch (e) { /* fall through to storage */ }
        api.storage.local.get(DEFAULTS, function (stored) { sendResponse(stored || DEFAULTS); });
      })();
      return true;  // async sendResponse (Chrome MV3)
    }
    if (!msg || msg.type !== "locamask-inject-main" || !sender.tab || !sender.tab.id || !api.scripting) return;
    var target = { tabId: sender.tab.id };
    api.scripting.executeScript({
      target: target, world: "MAIN",
      func: function (cfg) { window.__LOCAMASK__ = cfg; },
      args: [msg.cfg]
    }).then(function () {
      return api.scripting.executeScript({ target: target, world: "MAIN", files: ["page.js"] });
    }).then(function () { sendResponse({ ok: true }); })
      .catch(function () { sendResponse({ ok: false }); });
    return true;  // async sendResponse (Chrome MV3)
  });
}
