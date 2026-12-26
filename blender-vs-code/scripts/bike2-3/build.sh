set -e
cd /work
blender -b --factory-startup --python-exit-code 1 -P src/bike.py
