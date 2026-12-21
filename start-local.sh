#!/usr/bin/env bash
# Run the Face Search portal on this Mac/Linux computer:  bash start-local.sh
set -e
cd "$(dirname "$0")"
if [ ! -d .venv ]; then
  echo "Setting up for the first time, this takes a few minutes..."
  python3 -m venv .venv
fi
. .venv/bin/activate
python -m pip install --upgrade pip >/dev/null
python -m pip install -e .
python scripts/run_local.py
