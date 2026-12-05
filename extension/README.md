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
  Add-on…** → select `extension/manifest.json` (temporary: reloads needed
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
