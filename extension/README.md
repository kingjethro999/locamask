# LocaMask browser extension

Manifest V3 extension that overrides `navigator.geolocation` in the page
world with your chosen coordinates (see `page.js`), configured from the
popup (`popup.html`/`popup.js`, settings in `chrome.storage.local`).

## Install

- Chrome / Chromium / Edge / Brave: `chrome://extensions` → enable
  **Developer mode** → **Load unpacked** → select this `extension/` folder
  (or run `locamask extension-path` in the repo root; or `locamask browser`
  to launch a Chromium browser with it pre-loaded).
- Firefox: **Now available on Firefox Add-ons (AMO)** — install directly from
  [addons.mozilla.org/addon/locamask](https://addons.mozilla.org/addon/locamask/).
  Or manual install: `about:debugging#/runtime/this-firefox` → **Load Temporary
  Add-on…** → select `extension/manifest.firefox.json` (file filter: All Files).
  Firefox uses `background.scripts`; Chrome's `manifest.json` uses
  `service_worker` and will be rejected by Firefox.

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
**IP-based geolocation**. For that use a VPN/proxy. It also cannot spoof
sites that cross-check multiple signals (IP, timezone, language, locale);
educational use only.

## Syncing from the CLI

The popup settings and the CLI state (`locamask set …`) are separate stores.
To make the CLI the source of truth:

1. Run `locamask serve` (or one-shot `locamask browser --serve`). It serves
   your CLI state at `http://127.0.0.1:8765/location`.
2. Reload the tab once: `content.js` fetches the CLI state first (700 ms
   timeout, via the background. See below) and injects it; if the server
   isn't reachable it falls back to the popup settings.
3. After that first load, updates are live: the content script polls the CLI
   every 2s (and reacts to popup storage changes instantly), updating a
   `#\_\_locamask_config\_\_` JSON element that `page.js` re-reads on every
   geolocation call. `locamask off` / popup toggle applies without reload.
3. Or open the popup and press **Sync from CLI** to copy the current CLI
   coordinates/toggle into the popup settings immediately.

After changing the extension code, reload it at `chrome://extensions`
(refresh icon on the LocaMask card) and reload your tabs.

## Strict-CSP sites (injection cascade)

Some sites (including OpenFreeMap-based ones) send a CSP without
`'unsafe-inline'`, which blocks classic inline-`<script>` injection
(`Executing inline script violates CSP …`). The content script therefore
injects `page.js` in this order, first success wins:

1. **External extension script** (`<script src=chrome-extension://…/page.js>`,
   config in `dataset`). Allowed when the page CSP lists the extension origin.
2. **Privileged MAIN-world injection** via the background
   (`scripting.executeScript`, config set first, then `page.js` file). Not subject to page CSP.
3. Inline script text (fallback for pages without CSP).

Config itself is resolved by the background: it fetches
`http://127.0.0.1:8765/location` in the privileged extension context
(loopback fetch from an HTTPS page's content script is blocked as mixed
content in Chromium) and falls back to popup storage.

## Privacy

See [`../PRIVACY.md`](../PRIVACY.md): no data leaves the device except the
coordinates websites read via geolocation, and optional sync to the user's
own localhost CLI server. No accounts, analytics, or third-party sharing.

## Branding

- Shape: the popup body is a rounded shell (18px radius, inset on a
  darker `#050D18` backdrop). Browsers own the popup *window's* outer
  corners, so the rounding lives on the UI shell inside it.
- Controls: hand-built, not browser defaults. Gold toggle switch for
  Mask, custom step-up/step-down chevron buttons on every numeric field
  (native spinners hidden; hold to repeat), and a custom Preset dropdown
  with a gold check on the selected entry. All keyboard accessible
  (focus rings, Esc closes the dropdown, arrow-focusable options).
- Palette: deep navy `#0A1930` surface, gold `#E3B341` primary accent
  (Save button, logo, focus rings, status), blue `#3D7BDB` secondary
  (Sync button, links). Solid colours only. No gradients. System font
  stack; press feedback is instant (`:active` scale) and disabled under
  `prefers-reduced-motion`.
- Logo: `assets/logo.svg` (source) rendered to `icon48.png` /
  `icon128.png`. Pin geometry is based on Lucide's `map-pin` icon
  (ISC License, https://lucide.dev), recoloured gold on navy.

## Standalone profiles (no CLI needed)

The popup is fully functional on its own. The CLI is an optional sync
source, not a requirement:

- Type coordinates (or use the steppers), name it under **New profile name**,
  and press **Save profile**. Profiles persist in `chrome.storage.local`
  (`locamask_profiles_v1`) on this browser profile and appear in the Preset
  dropdown below the built-ins.
- Selecting a profile applies its coordinates immediately (and writes
  through to the CLI when `locamask serve` is running).
- Delete this profile appears while one of your own profiles is selected;
  built-in presets (school-gate, brothers-school, abuja, lagos) can't be
  deleted or overwritten.
- The Mask switch, Save, and profile operations all follow the same rule:
  extension storage is the fallback truth, the CLI (when reachable) is the
  shared truth across tabs/contexts. Without the CLI, everything still works
  per-browser-profile; profiles just don't roam to other machines.

## Packaging (Chrome + Firefox zips)

```sh
python3 scripts/bundle-extension.py            # both, concurrently -> dist-extension/
python3 scripts/bundle-extension.py chrome     # just locamask-chrome.zip
python3 scripts/bundle-extension.py firefox --outdir ~/Desktop
```

- `locamask-chrome.zip`. `manifest.json` as-is (MV3 `service_worker` background).
- `locamask-firefox.zip`. `manifest.firefox.json` written as `manifest.json`
  (`background.scripts`; Firefox has no extension service workers).
All other files are identical between the two zips; neither contains the
other browser's manifest file. Load the Chrome zip unpacked in
`chrome://extensions`, or use the Firefox zip via **Load Temporary Add-on**
(or sign it for permanent AMO/self-distribution installs).

## Submission notes (for AMO reviewers)

- No remote code: every executable file ships in the package
  (`page.js`, `content.js`, `background.js`, `popup.js`). The only network
  fetch is to the user's *own* machine (`http://127.0.0.1:8765/location`,
  the optional LocaMask CLI) and it returns JSON configuration only
  (coordinates/enabled/profile). Never executable code, which is never
  downloaded or evaluated.
- Data: user-entered coordinates/profiles are stored locally
  (`chrome.storage`). With the CLI sync server running they are also sent
  to the user's own localhost server (write-through on Save/toggle) and
  read back on page load. Nothing is sent to the developer or any third
  party; there are no accounts, analytics, or ads. The Firefox manifest
  declares this as required `locationInfo` data collection.
- Permissions: `storage` (settings/profiles), `scripting` (strict-CSP
  fallback injection of the bundled `page.js` into the MAIN world),
  host permissions (the override must run on pages the user visits, plus
  loopback for CLI sync).
- To test: load the Firefox zip as a temporary add-on, open any page,
  run `navigator.geolocation.getCurrentPosition(console.log)` in DevTools
  with the mask ON (popup). It returns the popup coordinates. The CLI is
  optional; without it the popup alone fully exercises the extension.
