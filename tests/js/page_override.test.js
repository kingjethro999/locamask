// Node vm harness for extension/page.js: runs the page-world override in a
// fake browser (sandbox with a stub navigator.geolocation) and asserts the
// masked / pass-through behaviour. Run: node --test tests/js/page_override.test.js
"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const CODE = fs.readFileSync(path.join(__dirname, "..", "..", "extension", "page.js"), "utf8");

function loadPage(cfg, withPermissions) {
  const calls = [];
  const fakeGeo = {
    getCurrentPosition(success) {
      calls.push("get");
      if (success) success({ coords: { latitude: 1, longitude: 2, accuracy: 999 }, timestamp: 111 });
    },
    watchPosition(success) {
      calls.push("watch");
      if (success) success({ coords: { latitude: 1, longitude: 2, accuracy: 999 }, timestamp: 111 });
      return 99;
    },
    clearWatch(id) { calls.push("clear:" + id); },
  };
  const sandbox = { console, setTimeout, navigator: { geolocation: fakeGeo } };
  if (withPermissions) {
    sandbox.Permissions = function Permissions() {};
    sandbox.Permissions.prototype.query = () => Promise.resolve({ state: "prompt" });
  }
  sandbox.window = sandbox;
  if (cfg !== undefined) sandbox.__LOCAMASK__ = cfg;
  vm.createContext(sandbox);
  vm.runInContext(CODE, sandbox);
  return { sandbox, geo: sandbox.navigator.geolocation, calls };
}

const ENABLED = { enabled: true, latitude: 8.84979, longitude: 7.87825, accuracy_m: 25 };

test("enabled: getCurrentPosition returns masked coords, original untouched", () => {
  const { geo, calls } = loadPage(ENABLED, false);
  let got = null;
  geo.getCurrentPosition((p) => { got = p; });
  return new Promise((resolve) => setTimeout(() => {
    assert.equal(calls.length, 0);
    assert.equal(got.coords.latitude, 8.84979);
    assert.equal(got.coords.longitude, 7.87825);
    assert.ok(got.coords.accuracy > 0 && got.coords.accuracy <= 28);
    assert.equal(typeof got.timestamp, "number");
    resolve();
  }, 10));
});

test("enabled: watchPosition yields masked fixes with its own ids", () => {
  const { geo } = loadPage(ENABLED, false);
  const seen = [];
  const id1 = geo.watchPosition((p) => seen.push(p.coords.latitude));
  const id2 = geo.watchPosition(() => {});
  assert.notEqual(id1, id2);
  assert.notEqual(id1, 99);
  geo.clearWatch(id1); // must not throw
  return new Promise((resolve) => setTimeout(() => {
    assert.deepEqual(seen, [8.84979]);
    resolve();
  }, 10));
});

test("disabled: calls pass through to the real geolocation", () => {
  const { geo, calls } = loadPage({ enabled: false, latitude: 8.8, longitude: 7.8, accuracy_m: 25 }, false);
  let got = null;
  geo.getCurrentPosition((p) => { got = p; });
  assert.deepEqual(calls, ["get"]);
  assert.equal(got.coords.latitude, 1);
});

test("enabled: Permissions.query reports geolocation granted", async () => {
  const { sandbox } = loadPage(ENABLED, true);
  const res = await sandbox.Permissions.prototype.query({ name: "geolocation" });
  assert.equal(res.state, "granted");
});

test("no config injected: navigator.geolocation left alone", () => {
  const { geo, calls } = loadPage(undefined, false);
  let got = null;
  geo.getCurrentPosition((p) => { got = p; });
  assert.deepEqual(calls, ["get"]);
  assert.equal(got.coords.latitude, 1);
});
