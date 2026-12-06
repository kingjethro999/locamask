# LocaMask browser extension

Manifest V3 extension that overrides `navigator.geolocation` in the page
world with your chosen coordinates (see `page.js`), configured from the
popup (`popup.html`/`popup.js`, settings in `chrome.storage.local`).

## Install

- **Chrome / Chromium / Edge / Brave:** `chrome://extensions` → enable
  **Developer mode** → **Load unpacked** → select this `extension/` folder
  (or run `locamask extension-path` in the repo root; or `locamask browser`
  to launch a Chromium browser with it pre-loaded).
- **Firefox:** `about:debugging#/runtime/this-firefox` → **Load Temporary
  Add-on…** → select `extension/manifest.firefox.json` with the picker on **All Files** (Firefox uses `background.scripts`; Chrome's `manifest.json` uses `service_worker` and will be rejected by Firefox) (temporary: reloads needed
  after browser restart; permanent install needs signing).

## Files

| File | Role |
|---|---|
| `manifest.json` | MV3 wiring (content script, popup, storage) |
| `content.js` | Isolated-world injector: reads settings, injects `page.js` |
| `page.js` | Page-world `navigator.geolocation` + permissions override |
| `background.js` | Seeds defaults on install |
| `popup.*` | Toggle/preset/coordinate UI |
| `assets/` | Toolbar icons |

## Verify it works

1. Save coordinates in the popup with **Mask location** on.
2. Reload a tab running e.g. Google Maps, or open DevTools console and run
   `navigator.geolocation.getCurrentPosition(p => console.log(p.coords))`.
   You should see your masked latitude/longitude.

## Limitation

This changes what JS reads from `navigator.geolocation`. It cannot change
**IP-based geolocation** — for that use a VPN/proxy. It also cannot spoof
sites that cross-check multiple signals (IP, timezone, language, locale);
educational use only.

## Syncing from the CLI

The popup settings and the CLI state (`locamask set …`) are separate stores.
To make the CLI the source of truth:

1. Run `locamask serve` (or one-shot `locamask browser --serve`) — it serves
   your CLI state at `http://127.0.0.1:8765/location`.
2. Reload the tab: `content.js` fetches the CLI state first (700 ms timeout)
   and injects it; if the server isn't reachable it falls back to the popup
   settings.
3. Or open the popup and press **Sync from CLI** to copy the current CLI
   coordinates/toggle into the popup settings immediately.

After changing the extension code, reload it at `chrome://extensions`
(refresh icon on the LocaMask card) and reload your tabs.
