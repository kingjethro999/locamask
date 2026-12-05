# LocaMask — project write-up (assignment notes)

## 1. Problem & objectives

Maps and websites can request a device's live location through the browser
(`navigator.geolocation`). That permission is all-or-nothing: a student
testing a geo-aware page, or a privacy-conscious user, cannot simply say
"tell the site I am near my school gate instead". Teams hit a related
problem in reverse — nobody should have to share a precise live fix when a
coarse, chosen area (8.84979°, 7.87825°) is enough for the task at hand.

**Objective:** a local tool — no server, no account — that lets the device
owner toggle the *reported* location between their real fix and chosen
nearby coordinates (e.g. the school-gate and brother's-school examples in
the brief, 8.95533°, 7.70401°), for websites and for local programs.

Success criteria: (a) one command toggles the mask; (b) a website reading
geolocation sees the masked coordinates; (c) local apps can query the same
state; (d) nothing leaves the machine; (e) limits (notably IP-based
location) are understood and documented, not hidden.

## 2. Background: how websites know where you are

| Signal | How it works | Masked by LocaMask? |
|---|---|---|
| `navigator.geolocation` | Browser/OS GPS/Wi-Fi fix; permission-gated | **Yes** — extension override |
| IP geolocation | ISP IP → city database lookup | No — needs a remote VPN/proxy exit |
| Timezone/locale | OS settings & headers | No (documented mismatch risk) |
| Network timing / history | Latency, past visits, account data | No |

Understanding this table is the core security lesson of the project:
"location" is not one thing. LocaMask deliberately solves the first row
locally and transparently, and refuses to pretend to solve the rest.

## 3. Design choices

- **Python CLI, standard library only.** Runs on the school PC without
  downloads; no supply-chain risk. Commands mirror git-like verbs
  (`preset use`, `status`, `history`, `export/import`) so the tool is
  immediately familiar.
- **Browser extension (Manifest V3), not a proxy.** `content.js` injects
  `page.js` into the page world, where it replaces `navigator.geolocation`
  (get/watch/clear + permission state). A MITM proxy would fight HTTPS
  certificate pinning and break honest pass-through when the mask is off;
  the extension is reversible and auditable.
- **Localhost JSON server (`127.0.0.1` only, enforced in code)** so local
  programs can read the same masked state as websites.
- **Private storage:** profiles/state/history as atomic JSON files with
  `0600` permissions in the user's own config dirs; history capped at 500.
- **Presets + "near horizons":** named places (built-ins from the brief)
  plus uniform random points within N km (seedable for reproducible demos).

## 4. Implementation walkthrough (main flows)

**Mask ON at a preset:** `locamask preset use school-gate` validates the
coordinates, writes `state.json` (enabled, coords, accuracy, timestamp),
appends a history entry, and prints confirmation. The extension popup holds
the same preset/coordinate settings in `chrome.storage.local`;
`content.js` reads them at `document_start`, injects
`window.__LOCAMASK__` + `page.js`, and sites receive the masked fix
(with ±10% accuracy jitter, like real GPS noise). **Mask OFF:** CLI
`off`/popup toggle → page.js is a pass-through to the real geolocation;
stored coordinates become inert.

**Local apps:** `locamask serve` → `GET /location` returns the state JSON;
`/health`, `/presets`, `/history`, and a `/demo` page are also served.
Non-localhost binds are rejected in `server.make_server`.

**Random nearby point:** bearing ~ U(0°,360°), distance = radius×√U
(uniform over the disc), destination computed on a sphere (R = 6371.0088 km).

## 5. Testing & results

- **Python unit tests** (`python3 -m unittest discover -s tests`): coordinate
  validation bounds (incl. NaN/∞), haversine/bearing/destination round-trips,
  version rollover (`0.0.9→0.1.0`, `0.99.9→1.0.0`), storage permissions,
  profiles/state/history, every CLI command, server routes + localhost guard,
  packaging/extension-manifest consistency. All passing.
- **Browser-side tests:** a Node `vm` harness (`tests/js/page_override.test.js`)
  loads the real `extension/page.js` against a stub `navigator` and proves:
  masked get/watch when enabled, untouched pass-through when disabled,
  permission-query behaviour, and no-op without injected config.
- **CI** runs the suite on Linux/Windows/macOS × Python 3.10/3.13 (it caught
  real Windows UTF-8/path bugs during development). CodeQL analyses Python
  and JavaScript.
- **Live check:** the `demo/` page prints `navigator.geolocation` directly —
  real fix with the mask off; the preset fix (e.g. 8.84979°, 7.87825°) with
  it on. Example CLI session in the README/`examples/demo.sh`.

## 6. Limitations, ethics & conclusion

LocaMask masks *reported* location only. IP-based geolocation, timezone,
and site-side cross-checks can still reveal the real area — using it to
deceive others, evade lawful obligations, or fake presence would be misuse.
Used as intended — testing geo features, classroom demonstration, and
choosing what coarse area a site may know — it is a legitimate privacy and
development tool: local-first, no telemetry, no server, fully reversible.

**Future work:** coherence presets (timezone/locale derived from masked
coords), an optional local proxy, Android mock-location support, and a
VPN exit-node deployment to also address IP geolocation (with its cost and
legal/terms considerations). The codebase is structured — CLI, core, server,
extension — so each is an independent extension point.
