#!/bin/sh
# One-shot dev setup from a fresh clone: hooks + editable install (optional).
set -e
./scripts/install-hooks.sh
if command -v pip3 >/dev/null 2>&1; then
  pip3 install -e . || echo "pip install failed — you can still run: python3 -m locamask --help"
else
  echo "pip3 not found — run without installing: python3 -m locamask --help"
fi
echo "Done. Try: python3 -m locamask preset use school-gate && python3 -m locamask status"
