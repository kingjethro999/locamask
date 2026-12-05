#!/bin/sh
# Run once after cloning: enables the every-commit version bump hook.
set -e
git config core.hooksPath .githooks
chmod +x .githooks/pre-commit scripts/bump_version.py scripts/install-hooks.sh
echo "Hooks installed: git config core.hooksPath = .githooks"
