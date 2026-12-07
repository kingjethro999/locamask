# LocaMask privacy policy

Last updated: 7 December 2026

LocaMask is a browser extension and command-line tool that lets you choose
the location websites see through `navigator.geolocation`, instead of your
real reported location.

## What data LocaMask handles

- The coordinates, accuracy value, on/off setting, and location profiles
  you enter or save in the extension popup or the CLI.
- Nothing else. LocaMask has no accounts, no analytics, no advertising,
  and no tracking.

## Where the data goes

- **Nowhere external.** Your settings and profiles are stored only on your
  own device: in the browser extension's local storage, and (if you use the
  CLI) in LocaMask's state files in your user config/state directories.
- **Optional local sync:** if you run `locamask serve`, the extension can
  exchange those same settings with the CLI over `http://127.0.0.1:8765`
  on your own machine. That server only accepts connections from your own
  computer. No data is sent to the developer or to any third party.
- Webpages you visit receive the masked coordinates through the browser's
  geolocation API, which is the entire purpose of the extension. Websites
  can still see your IP address; LocaMask does not mask IP-based location.

## Permissions, in plain terms

- **Storage:** save your toggle, coordinates, and profiles on this device.
- **Access to your data on all websites:** the extension must run on pages
  you visit so it can replace the location they read. It does not read page
  content for unrelated purposes.
- **Scripting:** fallback used only on strict-CSP pages to install the same
  bundled override code. No remote code is ever downloaded or executed;
  all executable code ships inside the extension package.
- **Localhost (127.0.0.1:8765):** optional sync with the LocaMask CLI
  running on your own computer.

## Your controls

- Turn masking off any time (popup switch or `locamask off`); your real
  location then passes through untouched.
- Delete saved profiles in the popup, or remove the extension and delete
  the CLI state directory to erase everything LocaMask stored.

## Contact

Questions or requests: open an issue at
https://github.com/kingjethro999/locamask/issues
