# LocaMask

[![CI](https://github.com/kingjethro999/locamask/actions/workflows/ci.yml/badge.svg)](https://github.com/kingjethro999/locamask/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/kingjethro999/locamask)](https://github.com/kingjethro999/locamask/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/kingjethro999/locamask?style=social)](https://github.com/kingjethro999/locamask/stargazers)

![LocaMask extension popup](docs/assets/popup.png)

**Locally toggle and mask the location your browser and apps report**. A
Python CLI plus a browser extension, built as an educational cyber-security
project. Point maps and websites at nearby coordinates (your school gate,
a friend's school, anywhere) instead of your live GPS fix, with one command.

> ⚠️ **Honest limitation (read this first):** LocaMask masks *reported*
> location. `navigator.geolocation` in the browser and the JSON served to
> your local apps. It does **not** mask **IP-based geolocation**: websites
> can still estimate your city from your IP address. For that you need a
> VPN/proxy. LocaMask has no VPN server and makes no network calls itself.

## Install

```sh
git clone https://github.com/kingjethro999/locamask.git
cd locamask
./scripts/install-hooks.sh     # optional unless you commit: version-bump hook
pip install -e .               # optional: provides the `locamask` command
./install.sh                   # …or the one-shot installer (Linux/macOS):
                               # venv + ~/.local/bin link, --uninstall to undo
.\install.ps1                  # Windows PowerShell equivalent (venv + PATH shim)
# …or just run it from the checkout, no install needed:
python3 -m locamask --help
```

Requires Python 3.10+. Standard library only. Nothing to download.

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

Built-in presets: `school-gate` (8.84979°, 7.87825°) and `brothers-school`
(8.95533°, 7.70401°), the example coordinates from the project brief, plus
generic `abuja` and `lagos` demos. Add your own with
`locamask preset add NAME LAT LON`.

## Browser extension (maps & websites)

```sh
locamask extension-path        # prints the extension/ folder
locamask browser               # or launch Chrome/Chromium yourself (below)
locamask browser firefox serve # shorthand: Firefox + sync server in one command
```

Install:

- **Chrome / Chromium / Edge / Brave:** open `chrome://extensions`, enable **Developer mode**, **Load unpacked**, select the folder printed by `locamask extension-path` (or run `locamask browser` to launch with the extension pre-loaded).
- **Firefox:** **now available on Firefox Add-ons (AMO)** — install directly from [addons.mozilla.org/addon/locamask](https://addons.mozilla.org/addon/locamask/). Permanent install, auto-updates, no temporary add-on reloads needed.

Manual install (Chrome/Chromium/Edge/Brave): open `chrome://extensions`, enable **Developer mode**, **Load unpacked**, select the folder printed by `locamask extension-path`. Firefox (temporary): `about:debugging` → **This Firefox** → **Load Temporary Add-on…** → choose `extension/manifest.firefox.json` (file filter: All Files). Firefox uses `background.scripts`; Chrome's `manifest.json` uses `service_worker` and will be rejected by Firefox.

In the extension popup you can toggle the mask, type coordinates, pick a
preset, or save your own named profiles (create/apply/delete, stored in the
browser profile. The popup works fully standalone, CLI sync is optional);
the page-world override then makes `navigator.geolocation` return
your masked position (with a small random accuracy jitter). Reload the tab
after changing settings. To verify: open a maps site or
`https://developer.mozilla.org/en-US/docs/Web/API/Geolocation_API` demo page,
or DevTools console: `navigator.geolocation.getCurrentPosition(console.log)`.

Syncing CLI to extension (important): the CLI state and the popup's stored
settings are separate. `locamask set …` alone does not change the browser.
Either set coordinates in the popup (the Mask switch applies immediately;
Save also writes through to the CLI when the server is reachable), **or** run
the localhost server and let the extension sync from it automatically:
`locamask serve` in one terminal (or the one-shot `locamask browser --serve`),
then reload the tab once. After that, changes apply live without reloads:
the content script polls the CLI every 2s and the page override re-reads its
config on every geolocation call, so `locamask off` (or the popup switch)
turns masking off in already-open tabs within seconds. Provided
`locamask serve` keeps running. With the server down, the popup's stored
settings govern the browser instead. The popup's **Sync from CLI** button
pulls + saves the CLI state on demand. Note: some map sites (e.g. OpenFreeMap demos) don't
centre on `navigator.geolocation` at all. Verify with the DevTools console
snippet above: if it prints your set coordinates, the mask works even if the
map itself doesn't move.

## Local apps: JSON server

```sh
locamask serve --port 8765     # http://127.0.0.1:8765/location
curl http://127.0.0.1:8765/health
curl http://127.0.0.1:8765/presets
```

Binds to `127.0.0.1` only. LocaMask refuses `--host 0.0.0.0`.

## Commands

| Command | What it does |
|---|---|
| `locamask status` | Current mask on/off + coordinates |
| `locamask set LAT LON [--label NAME]` | Mask ON at custom coordinates |
| `locamask on [preset]` / `off` / `toggle` | Turn masking on/off |
| `locamask preset list\|show\|use\|add\|remove` | Manage named locations |
| `locamask random --near LAT,LON --within-km N [--seed S] [--activate]` | Random nearby point |
| `locamask nearby LAT LON` | Presets sorted by distance from a point |
| `locamask history [--limit N]` | Recent mask changes |
| `locamask export [--output F]` / `import F` | Backup/restore profiles + state |
| `locamask init` / `reset` | Create dirs / clear state |
| `locamask doctor` | Diagnose python/config/extension/browser |
| `locamask serve [--port 8765]` | Localhost JSON server (`/location` etc.) |
| `locamask browser [--serve]` | Launch browser with extension; `--serve` also runs the sync server |
| `locamask extension-path` | Path to load as unpacked extension |
| `locamask completion bash\|zsh` | Shell completions |

Data lives in your user config/state dirs (override with `LOCAMASK_HOME`);
files are written `0600`. No telemetry, no network calls, no dependencies.

## Development

```sh
python3 -m unittest discover -s tests -v
./scripts/install-hooks.sh   # every commit auto-bumps VERSION by 0.0.1
```

Versioning & commit policy (one logical change per commit, hook bumps
`0.0.9 -> 0.1.0`, `0.99.9 -> 1.0.0`) are documented in `CLAUDE.md`.
See `docs/` for architecture, usage, and limitations. MIT licensed. See
`LICENSE`. Security reports: `SECURITY.md`. Made for learning: use it
responsibly and only where masking your own reported location is lawful.

## Demo page (great for a viva / presentation)

Open `demo/index.html` in your browser (or serve the repo with any static
server). It prints exactly what `navigator.geolocation` returns and the
distance from the school-gate preset:

1. Without the extension: your real reported position.
2. Load the extension, enable the mask at e.g. `brothers-school`, reload:
   the demo now shows 8.95533°, 7.70401° at ±accuracy. Proof the mask works.
3. Toggle the extension off + reload: back to the real fix.

`locamask serve` also prints current CLI state at `http://127.0.0.1:8765/`.

## FAQ

**Will this hide my location from a website that checks my IP?**
No. Only reported (GPS/browser) location. IP geolocation needs a VPN/proxy
(see the limitation box at the top and `docs/limitations-and-ethics.md`).

**Do I need to install anything?**
Python 3.10+ only. `./install.sh` / `.\install.ps1`, `pip install -e .`, `python3 -m locamask …`, or
`./locamask.sh …` from a checkout all work.

**Where is my data?**
Your user config/state dirs (`LOCAMASK_HOME` overrides), files `0600`.
Nothing is uploaded; uninstalling is deleting those folders + the extension.

**Firefox?** Load temporary add-on from `extension/manifest.firefox.json`
(README → Browser extension). Chrome-family can use `locamask browser`.
