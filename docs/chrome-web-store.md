# Store submission kit (Chrome / Edge / Opera)

Everything needed to list LocaMask in Chromium stores. Firefox (AMO) is
submitted separately with the Firefox zip.

## Package

```sh
python3 scripts/bundle-extension.py chrome --outdir dist-extension
# upload dist-extension/locamask-chrome.zip
```

## Chrome Web Store status

Ready except the **one-time $5 developer registration fee**, which only the
account holder can pay (there is no waiver). When paid:

1. Register at the Chrome Web Store Developer Dashboard (one-time $5).
2. Create item, upload `locamask-chrome.zip`.
3. Fill the listing from the copy below. Privacy policy URL:
   `https://github.com/kingjethro999/locamask/blob/main/PRIVACY.md`
4. Screenshot: `docs/assets/store-screenshot-1280x800.png` (1280x800).

### Listing copy

- **Name:** LocaMask
- **Summary (126/132):** Mask your location on maps and websites: replace browser geolocation with coordinates you choose. For privacy and geo testing.
- **Category:** Privacy & Security
- **Single purpose:** Mask the location websites see by overriding
  `navigator.geolocation` with coordinates the user chooses and saves.

Description:

LocaMask lets you choose the location websites see. Turn masking on and
your coordinates replace navigator.geolocation on any site. People use it
for privacy, travel checks, and testing location-based features. IP-based
location is not changed.

Masking is off by default. Turn it on in the popup to activate it.

It includes built-in presets and profiles you can save in your browser.
You can create, apply and delete profiles; they remain stored locally.

Latitude, longitude and accuracy fields have custom step buttons.

Optional sync with the free LocaMask CLI runs only on your own computer
at 127.0.0.1:8765, when you run locamask serve.

No accounts, analytics, ads, or third-party data sharing. All executable
code is bundled with the add-on.

Open source under the MIT licence.

### Permission justifications (for the review form)

- **storage:** saves the on/off setting, coordinates, and named profiles
  locally in the browser.
- **scripting:** fallback only, to inject the bundled page.js into the
  MAIN world on strict-CSP pages when the external extension script is
  blocked (external load is tried first).
- **Host permissions (all sites):** the core function must run on pages
  the user visits to replace their reported location. Masking is off by
  default and user-controlled.
- **127.0.0.1:8765:** optional sync with the user's own LocaMask CLI
  server running on their computer.

### Data practices answers

- **User data handled:** location coordinates the user themselves enters
  or selects (plus accuracy/profile name, enabled state).
- **Where it goes:** stored locally; exposed to websites through the
  browser geolocation API only while the user enables masking (the
  add-on's purpose); optionally sent to the user's own localhost CLI if
  they enable sync. Never sent to the developer or any third party.
- **Sold/transferred for advertising:** No. **Used for unrelated
  purposes:** No. **Remote code:** No — all executable code is bundled;
  the localhost sync returns JSON configuration only, never code.

## Free alternatives (no fee)

- **Microsoft Edge Add-ons (free):** register in Partner Center with a
  Microsoft account (no registration fee), create an extension submission,
  upload the same `locamask-chrome.zip`, reuse the listing copy above,
  category Privacy & Security, same privacy policy URL.
- **Opera Add-ons (free):** addons.opera.com/developer — upload the same
  Chromium zip for Opera review.

## Firefox (AMO)

Use `locamask-firefox.zip` (see extension/README.md submission notes).
Linter-clean at submission time: stable add-on ID plus
`locationInfo` data-collection declaration in `manifest.firefox.json`.
