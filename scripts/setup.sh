#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
[ -d .venv ] || python3.12 -m venv .venv
.venv/bin/python -c "import sys; assert sys.version_info[:2]==(3,12)"
.venv/bin/python -m pip install --dry-run -r backend/requirements.txt
.venv/bin/python -m pip install -r backend/requirements.txt
.venv/bin/python -m pip check
npm --prefix frontend install
