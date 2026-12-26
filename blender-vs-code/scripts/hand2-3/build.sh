#!/bin/bash
set -eu
cd /work
mkdir -p /work/out
blender -b -t 10 --factory-startup --python-exit-code 1 -P /work/src/hand.py
