# LocaMask — agent instructions (Claude / OpenCode: read this first)

LocaMask is a local, educational tool (cyber-security school project) that lets
a user toggle/mask the location seen by maps and websites: a Python CLI plus a
Manifest-V3 browser extension that overrides `navigator.geolocation`, plus a
localhost-only JSON server for local apps. Read `README.md` and `docs/` before
changing behaviour. Honesty rule: this masks *browser/app-reported* location;
it does NOT mask IP-based geolocation (that needs a VPN/proxy). Never claim
otherwise in docs or UI copy.

## Versioning — EVERY commit bumps by 0.0.1 (non-negotiable)

- `VERSION` is the source of truth, starting at `0.0.1` for the first commit.
- A pre-commit hook (`.githooks/pre-commit` -> `scripts/bump_version.py`, enabled
  via `git config core.hooksPath .githooks`; run `scripts/install-hooks.sh`)
  auto-bumps on **every** commit and re-stages `VERSION`, `locamask/__init__.py`,
  `pyproject.toml`, and `extension/manifest.json` so they always agree.
- Bump rule: patch + 1; `x.x.9 -> x.(x+1).0`; `x.99.9 -> (x+1).0.0`.
  Examples: 0.0.1->0.0.2, 0.0.9->0.1.0, 0.9.9->0.10.0, 0.99.9->1.0.0.
  So 10 commits from 0.0.0 == v0.1.0. Verify: `cat VERSION` and `git log --oneline | wc -l`.
- NEVER commit with `--no-verify`, never amend/rebase published history, never
  hand-edit `VERSION`/versions (the hook owns them; if the hook is missing,
  run `python3 scripts/bump_version.py` and stage the synced files).
- If a bumped file did not exist yet, the hook skips it safely.

## Commit granularity — one logical change per commit

- Commit EVERY feature, fix, logic piece, and edit separately (feat/fix/test/
  docs/chore/ci/refactor), conventional messages: `type(scope): summary`.
  A 12-feature task with ~50 fixes/edits should produce well over 100 commits.
- The point is a readable, revertable history: anyone can `git revert <sha>`
  to undo exactly one AI decision. Do not squash, do not batch unrelated edits.
- Run the relevant tests BEFORE committing (see below); a commit should leave
  the tree working (or clearly be a scaffold step toward the next commit).

## Workflow

1. Analyse the relevant files/docs first; keep changes consistent with them.
2. Implement the smallest complete step, add/extend its test, run tests.
3. Update docs in the same or the immediately following commit.
4. Commit (the hook bumps the version). Push `main` when done.

## Test / check commands

```sh
python3 -m unittest discover -s tests -v
python3 -m compileall -q locamask scripts tests
python3 scripts/bump_version.py --check
```

## Architecture map

- `locamask/cli.py` commands · `coords.py` validation · `geo.py` haversine/
  bearing/destination/random-in-radius · `models.py` dataclasses ·
  `paths.py` XDG/`LOCAMASK_HOME` locations · `storage.py` atomic 0600 JSON ·
  `profiles.py` built-in + user presets · `state.py` on/off/history ·
  `server.py` localhost JSON API · `browser.py` launch Chromium w/ extension ·
  `doctor.py` diagnostics · `completion.py` shell completions ·
  `install.sh`/`install.ps1` one-shot installers (venv + PATH link).
- `extension/` MV3 extension: `content.js` injects `page.js` (page-world
  `navigator.geolocation` override), `popup.*` sets coords/toggles, presets.

## Privacy & safety rules (repo code)

- Localhost only: the server must bind `127.0.0.1`, never `0.0.0.0`.
- No telemetry, no network calls, no third-party dependencies (stdlib only).
- Store user profiles/state under the user config dir with `0600` files;
  NEVER commit a user's real profiles/history into this repo.
- Validate latitude [-90,90] / longitude [-180,180] at every input boundary.
- Educational use only; keep the IP-geolocation limitation visible in docs/UI.
