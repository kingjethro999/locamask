#!/bin/sh
# Run LocaMask from a checkout without installing: ./locamask.sh status
DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PYTHONPATH="$DIR${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONPATH
exec python3 -m locamask "$@"
