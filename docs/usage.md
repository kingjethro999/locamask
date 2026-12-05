# Usage guide

## Everyday flow

```sh
locamask preset list
locamask preset use school-gate     # ON at 8.84979°, 7.87825°
locamask status
locamask off                        # OFF (coords kept but inert)
locamask toggle                     # back ON at last place
```

## Your own places

```sh
locamask preset add coffee-shop 8.86,7.90 --note "nearby cafe"
locamask preset show coffee-shop
locamask preset use coffee-shop
locamask preset remove coffee-shop   # user presets only; built-ins are permanent
```

## "Near horizons": random nearby point

```sh
locamask random --near 8.85467,7.91479 --within-km 5 --seed 42          # just print one
locamask random --within-km 5 --activate                                # around current masked place, and activate it
locamask nearby 8.85467 7.91479                                         # presets sorted by distance
```

Uniform sampling (radius × √U) means points spread evenly over the disc,
not clustered at the centre. Seeded runs are reproducible for demos.

## Accuracy

`--accuracy` (metres, default 25) is reported to sites/apps alongside the
coordinates, with ±10% jitter in the extension like real GPS noise.

## Where data lives & environment variables

| Variable | Effect |
|---|---|
| `LOCAMASK_HOME` | Single dir for config+state (great for tests/demos) |
| `XDG_CONFIG_HOME` | Config base (Linux) → `$XDG_CONFIG_HOME/locamask/` |
| `XDG_STATE_HOME` | State base (Linux) → `$XDG_STATE_HOME/locamask/` |

Files: `profiles.json` (your presets), `state.json` (on/off + coords),
`history.json` (last 500 changes) — all `0600`, atomic writes.

## Backup / move machines

```sh
locamask export --output backup.json
locamask import backup.json
```

## Troubleshooting

- **Site still shows real place:** reload the tab; check the popup toggle is
  ON; check `locamask doctor`; remember IP-based location is unaffected
  (see `docs/limitations-and-ethics.md`).
- **`locamask: command not found`:** run `python3 -m locamask …` from the
  checkout, or `pip install -e .`.
- **Extension won't load in Chrome:** use Load unpacked on the folder from
  `locamask extension-path`; fixed-size popup errors show invalid ranges.
- **State looks stale:** `locamask status`, `locamask history --limit 5`.

## Scripting & demos

Machine-readable output is available where scripts need it:
`locamask status --json`, `locamask doctor --json`,
`locamask preset list --json`. Exit code `2` means a handled input error
(bad coordinates, unknown preset, non-localhost bind) with the reason on
stderr. `sh examples/demo.sh` runs the whole flow in a temp home — ideal
for a presentation. Import the example presets with
`locamask import examples/profiles.json`.
