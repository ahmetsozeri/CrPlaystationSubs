#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../windows"
python3 -m unittest discover -s tests -v
python3 -m compileall -q .
