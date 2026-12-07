# Development & releasing

## Setup
```sh
./scripts/setup.sh   # hooks + editable install
python3 -m unittest discover -s tests -v
make check           # tests + compileall + version check (needs `make`)
```

## Versioning & commits (the short version — `CLAUDE.md` is normative)
- Every commit auto-bumps `VERSION` by `0.0.1` via `.githooks/pre-commit`
  (`scripts/install-hooks.sh` to enable; `--no-verify` is forbidden).
- Rollovers: `0.0.9 -> 0.1.0`, `x.9.9 -> x.10.0`, `0.99.9 -> 1.0.0`.
- Hook syncs `locamask/__init__.py`, `pyproject.toml`,
  `extension/manifest.json` to match `VERSION` — never hand-edit versions.
- One logical change per commit (`feat:`/`fix:`/`test:`/`docs:`/`ci:`…);
  tests before committing; docs with user-visible changes.

## CI/CD
- `CI` workflow: matrix (Linux/Windows/macOS × Python 3.10/3.13), unit tests,
  compile check, `node --check` on every extension script. A final `CI` job
  gates branch protection on `main`.
- `CodeQL` workflow analyses Python + JavaScript; Dependabot watches pip
  and GitHub Actions weekly.
- **Release:** after pushing, tag the current version and push the tag:
  ```sh
  git tag -a "v$(cat VERSION)" -m "v$(cat VERSION)"
  git push origin "v$(cat VERSION)"
  ```
  The Release workflow verifies tag == `VERSION`, builds sdist+wheel with
  `python -m build`, and publishes a GitHub release with generated notes.

## Adding a command (pattern)
1. Handler `cmd_*` in `locamask/cli.py` + registration before PARSER…,
   keeping the `__main__` guard last.
2. Smoke-test it with a temp `LOCAMASK_HOME`.
3. Tests in `tests/test_cli.py`, then commit handler and tests separately.

## One-shot installers
- `./install.sh` (Linux/macOS): creates/reuses `~/.local/share/locamask-venv`,
  editable-installs this checkout, links `locamask` into `~/.local/bin`.
  `./install.sh --uninstall [--purge]` removes the link (and venv with --purge).
  Overrides: `LOCAMASK_VENV`, `LOCAMASK_BIN_DIR`.
- `.\install.ps1` (Windows): same flow under `%LOCALAPPDATA%` with a
  `locamask.cmd` shim added to the user PATH; `-Uninstall [-Purge]` to undo.

## Publishing to PyPI (manual only — deliberately no automation)

PyPI publishing is **never automated** in this repo: there is no publish
workflow, and Dependabot only opens PRs (nothing auto-merges). A human runs
one local command:

1. On pypi.org, revoke any token that was ever shared in chat, email, or a
   screenshot — treat it as compromised. Create a fresh token scoped to the
   `locamask` project.
2. `cp .env.example .env` and paste the fresh token into `.env`
   (gitignored — never commit it; `.env.example` contains only a placeholder).
3. `./scripts/publish-pypi.sh --dry-run` to build + verify, then
   `./scripts/publish-pypi.sh` to upload. It refuses to run on a dirty
   working tree (`--allow-dirty` overrides) and never prints the token.

GitHub releases (tag-driven, this repo's own workflow) stay as-is — they
publish GitHub artifacts only, never to PyPI/npm.
