set -eu
cd /work
blender -b --factory-startup --python-exit-code 1 -P src/base.py
blender-ui /tmp/base.blend /work/src/finish.py
