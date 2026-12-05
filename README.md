# LocaMask

**Locally toggle and mask the location your browser and apps report** — a
Python CLI plus a browser extension, built as an educational cyber-security
project. Point maps and websites at nearby coordinates (your school gate,
a friend's school, anywhere) instead of your live GPS fix, with one command.

> ⚠️ **Honest limitation (read this first):** LocaMask masks *reported*
> location — `navigator.geolocation` in the browser and the JSON served to
> your local apps. It does **not** mask **IP-based geolocation**: websites
> can still estimate your city from your IP address. For that you need a
> VPN/proxy. LocaMask has no VPN server and makes no network calls itself.

## Install

```sh
git clone https://github.com/kingjethro999/locamask.git
cd locamask
./scripts/install-hooks.sh     # optional unless you commit: version-bump hook
pip install -e .               # optional: provides the `locamask` command
# …or just run it from the checkout, no install needed:
python3 -m locamask --help
```

Requires Python 3.9+. Standard library only — nothing to download.

## Quickstart

```sh
locamask preset list                       # see built-in locations
locamask preset use school-gate            # mask ON at 8.84979°, 7.87825°
locamask status                            # confirm
locamask off                               # mask OFF again
locamask set 8.95533 7.70401 --label custom
locamask random --near 8.85467,7.91479 --within-km 5 --activate   # "near horizons"
locamask history
```

Built-in presets: `school-gate` (8.84979°, 7.87825°), `brothers-school`
(8.95533°, 7.70401°) — the example coordinates from the project brief — plus
generic `abuja` and `lagos` demos. Add your own with
`locamask preset add NAME LAT LON`.

## Browser extension (maps & websites)

```sh
locamask extension-path        # prints the extension/ folder
locamask browser               # or launch Chrome/Chromium yourself (below)
```

Manual install (Chrome/Chromium/Edge/Brave): open `chrome://extensions`,
enable **Developer mode**, **Load unpacked**, select the folder printed by
`locamask extension-path`. Firefox: `about:debugging` → **This Firefox** →
**Load Temporary Add-on** → choose `extension/manifest.json`.

In the extension popup you can toggle the mask, type coordinates, or pick a
preset; the page-world override then makes `navigator.geolocation` return
your masked position (with a small random accuracy jitter). Reload the tab
after changing settings. To verify: open a maps site or
`https://developer.mozilla.org/en-US/docs/Web/API/Geolocation_API` demo page,
or DevTools console: `navigator.geolocation.getCurrentPosition(console.log)`.

## Local apps: JSON server

```sh
locamask serve --port 8765     # http://127.0.0.1:8765/location
curl http://127.0.0.1:8765/health
curl http://127.0.0.1:8765/presets
```

Binds to `127.0.0.1` only — LocaMask refuses `--host 0.0.0.0`.
