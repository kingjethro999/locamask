# Contributing to LocaMask

Thanks for helping with this educational cyber-security project.

## Setup

```sh
git clone https://github.com/kingjethro999/locamask.git
cd locamask
./scripts/install-hooks.sh   # enables the every-commit version bump
pip install -e .             # optional; the CLI also runs from the checkout
```

## Rules that keep history readable

- **One logical change per commit** (`feat:`/`fix:`/`test:`/`docs:`/`chore:`/`ci:`).
  Small, revertable commits — see `CLAUDE.md` for the full policy.
- **Version bumps are automatic**: the pre-commit hook bumps `VERSION` by
  `0.0.1` on every commit (`0.0.9 -> 0.1.0`, `0.99.9 -> 1.0.0`). Never use
  `--no-verify`, never hand-edit version files.
- Run tests before committing: `python3 -m unittest discover -s tests -v`
- Update `README.md`/`docs/` and `CHANGELOG.md` with user-visible changes.
- Python standard library only — please don't add dependencies.
- Security/privacy: localhost-only server, no telemetry, validate coordinates.
  Report vulnerabilities via `SECURITY.md`, not public issues.

## Pull requests

Open a PR against `main`, describe what/why, link any issue, paste test output.
