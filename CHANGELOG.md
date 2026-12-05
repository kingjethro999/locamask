# Changelog

All notable changes are recorded here. Version numbers bump by `0.0.1` on
every commit (see `CLAUDE.md`): `0.0.9 -> 0.1.0`, `0.99.9 -> 1.0.0`.
`git log --oneline` is the complete, commit-level history.

## [Unreleased]

### Added
- Every-commit versioning hook (`scripts/bump_version.py`, `.githooks/pre-commit`), starting at v0.0.1.
- Project scaffolding: MIT licence, README, contributing/security docs, agent instructions.
- CLI: `set/status/on/off/toggle`, presets (built-in school-gate/brothers-school + user), random-in-radius, nearby, history, export/import, init/reset, doctor, localhost `serve`, browser launch, completions.
- Core: coordinate validation, haversine/bearing/destination math, atomic 0600 JSON storage, XDG/`LOCAMASK_HOME` paths.
- Browser extension (MV3): page-world `navigator.geolocation` override, popup UI with presets, generated pin icons, install docs.
- CI/CD/security: multi-OS/multi-Python CI, CodeQL, Dependabot, release-on-tag workflow, templates, CODEOWNERS.
- `--json` outputs (status/doctor/preset list+search/history), `history --clear`, PowerShell completion, `serve --open`, static demo page served at `/demo`, Node override test harness, assignment write-up.
### Fixed
- CI-found portability bugs: EOL Python 3.9 dropped from matrix (≥3.10), explicit UTF-8 file reads in tests, Windows extension-path assertion, `preset list --json` handler wiring, server demo-page quoting.
