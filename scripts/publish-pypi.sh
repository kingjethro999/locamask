#!/bin/sh
# Manual PyPI publish for LocaMask — run by the maintainer only, locally.
# There is deliberately NO automated publishing workflow: a human runs this
# script, with a clean tree, using a token that lives only in ./.env.
#
# Setup (once):
#   cp .env.example .env   # then paste your real token into .env (never commit it)
# Usage:
#   ./scripts/publish-pypi.sh            # build + upload to PyPI
#   ./scripts/publish-pypi.sh --dry-run  # build + `twine check` only
set -eu

ROOT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$ROOT_DIR"
DRY_RUN=0
ALLOW_DIRTY=0
for arg in "$@"; do
  case "$arg" in
    --dry-run) DRY_RUN=1 ;;
    --allow-dirty) ALLOW_DIRTY=1 ;;
    *) echo "unknown option: $arg" >&2; exit 2 ;;
  esac
done

if [ ! -f .env ]; then
  echo "error: .env not found. Run: cp .env.example .env  (then paste your token)" >&2
  exit 1
fi
if [ "$ALLOW_DIRTY" != 1 ] && [ -n "$(git status --porcelain 2>/dev/null)" ]; then
  echo "error: working tree is dirty — commit first (or pass --allow-dirty)." >&2
  git status --short >&2
  exit 1
fi

# Parse known keys (case-insensitive); never source the file as shell code.
# Tolerates: PYPI_API_TOKEN=pypi-..., pypi=pypi-..., a bare pypi-... line,
# and surrounding quotes/spaces. The token value itself is never printed.
PYPI_API_TOKEN=""; PYPI_REPOSITORY_URL=""
while IFS='=' read -r key value || [ -n "$key" ]; do
  trimmed=$(printf '%s' "$value" | sed 's/^ *//; s/ *$//')
  trimmed=$(printf '%s' "$trimmed" | sed "s/^'//; s/'$//; s/^\"//; s/\"$//")
  lower_key=$(printf '%s' "$key" | tr '[:upper:]' '[:lower:]' | tr -d ' ')
  case "$lower_key" in
    pypi_api_token|twine_password|pypi_token|api_token|token|pypi)
      if [ -n "$trimmed" ]; then PYPI_API_TOKEN=$trimmed; fi ;;
    pypi_repository_url|repository_url)
      PYPI_REPOSITORY_URL=$trimmed ;;
    *)
      case "$key" in
        pypi-*) PYPI_API_TOKEN=$key ;;
      esac ;;
  esac
done < .env
case "$PYPI_API_TOKEN" in
  pypi-*) ;;
  AgEI*) PYPI_API_TOKEN="pypi-$PYPI_API_TOKEN" ;;  # stored without prefix
esac
if [ -z "$PYPI_API_TOKEN" ]; then
  echo "error: PYPI_API_TOKEN is empty in .env" >&2; exit 1
fi
case "$PYPI_API_TOKEN" in
  pypi-*) ;;
  *) echo "warning: token does not start with 'pypi-' — check you pasted the whole token." >&2 ;;
esac

PUBLISH_VENV="${LOCAMASK_PUBLISH_VENV:-$HOME/.local/share/locamask-publish-venv}"
if [ ! -x "$PUBLISH_VENV/bin/python" ]; then
  echo "Creating publish venv at $PUBLISH_VENV ..."
  python3 -m venv "$PUBLISH_VENV"
fi
"$PUBLISH_VENV/bin/pip" install --quiet build twine

rm -rf dist-pypi
"$PUBLISH_VENV/bin/python" -m build --outdir dist-pypi
VERSION=$(cat VERSION)
echo "Built LocaMask $VERSION in dist-pypi/:"
ls dist-pypi

export TWINE_USERNAME="__token__"
export TWINE_PASSWORD="$PYPI_API_TOKEN"
if [ "$DRY_RUN" = 1 ]; then
  "$PUBLISH_VENV/bin/twine" check dist-pypi/*
  echo "Dry run OK. Re-run without --dry-run to upload."
else
  if [ -n "$PYPI_REPOSITORY_URL" ]; then
    "$PUBLISH_VENV/bin/twine" upload --non-interactive --repository-url "$PYPI_REPOSITORY_URL" dist-pypi/*
  else
    "$PUBLISH_VENV/bin/twine" upload --non-interactive dist-pypi/*
  fi
  echo "Published LocaMask $VERSION to PyPI."
fi
