#!/bin/bash
set -euo pipefail
cd /work
mkdir -p out
scratch=$(mktemp -d)
trap 'rm -f "$scratch/base.blend"; rmdir "$scratch"' EXIT
export HAND_BASE="$scratch/base.blend"
blender -b --factory-startup --python-exit-code 1 -P /work/src/hand.py
blender-ui "$HAND_BASE" /work/src/hand.py
