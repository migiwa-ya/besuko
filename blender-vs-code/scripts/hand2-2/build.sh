set -eu
mkdir -p /work/out
blender -b --factory-startup --python-exit-code 1 -P /work/src/hand.py
