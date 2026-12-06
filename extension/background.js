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

// Fallback injector for strict-CSP pages: the content script asks us (its
// <script src> was blocked); scripting.executeScript in the MAIN world is a
// privileged extension API and is not subject to the page's CSP.
var api = typeof browser !== "undefined" ? browser : chrome;
if (api.runtime && api.runtime.onMessage) {
  api.runtime.onMessage.addListener(function (msg, sender, sendResponse) {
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
