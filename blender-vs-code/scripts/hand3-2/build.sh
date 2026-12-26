#!/bin/bash
set -e
mkdir -p /work/out
cd /work/src
blender -b --factory-startup -t 6 --python-exit-code 1 -P hand.py
