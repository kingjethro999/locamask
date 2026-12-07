// LocaMask page-world override. Config arrives via (in order):
//   1. dataset.locamaskConfig on this <script> element (external load —
//      the CSP-safe path: no inline script executes), or
//   2. window.__LOCAMASK__ set by the privileged MAIN-world injector.
// When disabled this file is a pass-through (real geolocation untouched).
(function () {
  "use strict";
  var cfg = null;
  try {
    var cs = document.currentScript;
    if (cs && cs.dataset && cs.dataset.locamaskConfig) cfg = JSON.parse(cs.dataset.locamaskConfig);
  } catch (e) { /* fall through to window.__LOCAMASK__ */ }
  if (!cfg) cfg = window.__LOCAMASK__;
  if (!cfg || !window.navigator || !navigator.geolocation) return;

  // Live config: the content script keeps a JSON script element
  // (#__locamask_config__) updated (popup storage changes + CLI poll), so
  // toggling `locamask off` or the popup switch applies WITHOUT reload.
  function readCfg() {
    try {
      var el = document.getElementById("__locamask_config__");
      if (el && el.textContent) {
        var j = JSON.parse(el.textContent);
        if (j && typeof j.latitude === "number") return j;
      }
    } catch (e) { /* fall back to the config captured at load */ }
    return cfg;
  }
  if (window.__LOCAMASK_INSTALLED__) return;
  window.__LOCAMASK_INSTALLED__ = true;

  var original = navigator.geolocation;
  var origGet = original.getCurrentPosition && original.getCurrentPosition.bind(original);
  var origWatch = original.watchPosition && original.watchPosition.bind(original);
  var origClear = original.clearWatch && original.clearWatch.bind(original);
  var watchers = new Map();
  var nextId = 1;

  function makePosition() {
    var c = readCfg() || cfg;
    var jitter = 0.9 + Math.random() * 0.2; // ±10% accuracy jitter, like real GPS
    var coords = {
      latitude: c.latitude,
      longitude: c.longitude,
      accuracy: Math.max(1, Math.round((c.accuracy_m || 25) * jitter)),
      altitude: null,
      altitudeAccuracy: null,
      heading: null,
      speed: null,
      toJSON: function () { return { latitude: this.latitude, longitude: this.longitude, accuracy: this.accuracy }; }
    };
    return { coords: coords, timestamp: Date.now() };
  }

  function denied(errorCb) {
    var err = { code: 1, PERMISSION_DENIED: 1, POSITION_UNAVAILABLE: 2, TIMEOUT: 3, message: "Location permission denied by LocaMask (mask is OFF)" };
    if (typeof errorCb === "function") setTimeout(function () { errorCb(err); }, 0);
  }

  var masked = {
    getCurrentPosition: function (success, error, options) {
      var c = readCfg();
      if (!c || !c.enabled) {
        if (origGet) return origGet(success, error, options);
        return denied(error);
      }
      if (typeof success !== "function") return;
      setTimeout(function () { success(makePosition()); }, 0);
    },
    watchPosition: function (success, error, options) {
      var id = nextId++;
      var c = readCfg();
      if (!c || !c.enabled) {
        return origWatch ? origWatch(success, error, options) : (denied(error), id);
      }
      watchers.set(id, success);
      if (typeof success === "function") setTimeout(function () { success(makePosition()); }, 0);
      return id;
    },
    clearWatch: function (id) {
      watchers.delete(id);
      if (origClear) { try { origClear(id); } catch (e) { /* not a real id */ } }
    }
  };

  try { Object.defineProperty(navigator, "geolocation", { value: masked, configurable: true }); }
  catch (e) { try { navigator.geolocation = masked; } catch (e2) { /* hardened pages */ } }

  // Report "granted" for geolocation permission queries while masking on.
  if (cfg.enabled && window.Permissions && Permissions.prototype && Permissions.prototype.query) {
    var origQuery = Permissions.prototype.query;
    Permissions.prototype.query = function (descriptor) {
      if (descriptor && descriptor.name === "geolocation") {
        return Promise.resolve({ state: "granted", onchange: null, addEventListener: function () {}, removeEventListener: function () {} });
      }
      return origQuery.call(this, descriptor);
    };
  }
})();
