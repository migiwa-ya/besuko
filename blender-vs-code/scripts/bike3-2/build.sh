set -e
cd /work/src
blender -b --factory-startup --python-exit-code 1 -P bike.py
