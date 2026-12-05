#!/bin/sh
# LocaMask viva demo: exercises the main CLI flow in a throwaway HOME.
# Usage: sh examples/demo.sh   (from the repo root; safe: touches nothing real)
set -eu
export LOCAMASK_HOME="$(mktemp -d)"
trap 'rm -rf "$LOCAMASK_HOME"' EXIT
run_lm() { printf '\n$ locamask %s\n' "$*"; python3 -m locamask "$@"; }
run_lm preset list
run_lm preset use school-gate
run_lm status
run_lm random --near 8.85467,7.91479 --within-km 5 --seed 42
run_lm nearby 8.85467 7.91479
run_lm off
run_lm toggle
run_lm history
printf '\nDemo done.\n'
