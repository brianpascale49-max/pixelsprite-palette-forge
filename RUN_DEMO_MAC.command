#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 cli/pixelsprite_batch.py --mode demo --input examples --out _demo_out
printf '%s\n' "Open _demo_out to view your sprites and atlas."
