#!/bin/bash
set -eu
cd /work
OPENBLAS_NUM_THREADS=1 blender -b --factory-startup --python-exit-code 1 -P src/hand.py
