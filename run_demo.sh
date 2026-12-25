#!/bin/sh
set -eu
cd "$(dirname "$0")"
export MPLCONFIGDIR="${TMPDIR:-/tmp}/eyebox-matplotlib"
python3 -m unittest -v
python3 eyebox.py "$@"
python3 eye_relief.py
