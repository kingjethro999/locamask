// LocaMask page-world override. Injected by content.js AFTER it sets
// window.__LOCAMASK__ = {enabled, latitude, longitude, accuracy_m}.
// When disabled this file is a pass-through (real geolocation untouched).
(function () {
  "use strict";
  var cfg = window.__LOCAMASK__;
  if (!cfg || !window.navigator || !navigator.geolocation) return;
  if (window.__LOCAMASK_INSTALLED__) return;
  window.__LOCAMASK_INSTALLED__ = true;

  var original = navigator.geolocation;
  var origGet = original.getCurrentPosition && original.getCurrentPosition.bind(original);
  var origWatch = original.watchPosition && original.watchPosition.bind(original);
  var origClear = original.clearWatch && original.clearWatch.bind(original);
  var watchers = new Map();
  var nextId = 1;

  function makePosition() {
    var jitter = 0.9 + Math.random() * 0.2; // ±10% accuracy jitter, like real GPS
    var coords = {
      latitude: cfg.latitude,
      longitude: cfg.longitude,
      accuracy: Math.max(1, Math.round((cfg.accuracy_m || 25) * jitter)),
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
      if (!cfg.enabled) {
        if (origGet) return origGet(success, error, options);
        return denied(error);
      }
      if (typeof success !== "function") return;
      setTimeout(function () { success(makePosition()); }, 0);
    },
    watchPosition: function (success, error, options) {
      var id = nextId++;
      if (!cfg.enabled) {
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
