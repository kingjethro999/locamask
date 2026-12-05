# Architecture

```
locamask browser ──load-extension──▶ Chromium
                                        ▲ page.js overrides
Tabs/sites ──navigator.geolocation──┘   navigator.geolocation
                                            ▲ injected by content.js
                                      extension settings (chrome.storage.local)
                                            ▲ popup sets coords/preset/toggle

Your shell ──locamask CLI──▶ profiles/state/history (0600 JSON in user dirs)
Local apps ──HTTP 127.0.0.1──▶ locamask serve ──reads same state file
```

## Components

| Piece | Files | Responsibility |
|---|---|---|
| CLI | `locamask/cli.py`, `__main__.py` | argparse commands, clean errors (exit 2), exit codes |
| Coordinates | `locamask/coords.py` | Range/finite validation, `LAT,LON` parsing, wrapping |
| Geo math | `locamask/geo.py` | Haversine, bearing, destination point, uniform random-in-radius |
| Models | `locamask/models.py` | `Profile`, `LocationState`, `HistoryEntry` dataclasses |
| Storage | `locamask/storage.py`, `paths.py` | Atomic writes, `0600`, XDG/`LOCAMASK_HOME` resolution |
| Presets | `locamask/profiles.py` | Built-ins (incl. brief examples) + user JSON profiles |
| State | `locamask/state.py` | On/off, activation, history (capped 500) |
| Server | `locamask/server.py` | `ThreadingHTTPServer`, localhost-only guard, JSON routes |
| Browser | `locamask/browser.py` | Detect Chrome/Chromium/Edge/Brave/Firefox; launch with extension |
| Diagnostics | `locamask/doctor.py` | Python/config/state/extension/browser checks |
| Extension | `extension/` | MV3: `content.js` injects `page.js` into page world; popup UI |

## Data flow (mask ON at a preset)

1. `locamask preset use school-gate` → `StateStore.activate()` writes
   `state.json` (enabled, coords, accuracy, timestamp) + history entry.
2. Browser: content script reads `chrome.storage.local` (set via popup —
   note the popup and CLI store settings in their own native stores; both
   hold the same preset coordinates) and injects config + `page.js`.
3. Site calls `navigator.geolocation.getCurrentPosition(cb)` → page.js
   returns masked coords; `watchPosition`/`Permissions.query` agree.
4. Local app: `GET http://127.0.0.1:8765/location` returns the same state.

## Design choices (and why)

- **Python stdlib only:** zero install friction on a school PC, no supply-
  chain risk, runs anywhere Python 3.10+ runs. Trade-off: no async framework.
- **Extension injection, not a proxy:** a localhost MITM proxy would be
  fragile with HTTPS pinning/certs; extension override is transparent,
  reversible, and honest about scope (JS-reported location).
- **Files with 0600 + atomic replace:** surviving crashes, no world-readable
  location history on shared machines.
- **Localhost bind enforced in code** (`server.make_server` rejects anything
  but `127.0.0.1`/`localhost`): privacy cannot be misconfigured away via CLI.
