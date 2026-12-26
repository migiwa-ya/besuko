set -eu
cd /work/src
mkdir -p /work/out
blender -b --factory-startup -t 6 --python-exit-code 1 -P hand.py
