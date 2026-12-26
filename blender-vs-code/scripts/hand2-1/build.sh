#!/bin/bash
set -e
cd /work/src
blender -b -t 16 --factory-startup --python-exit-code 1 -P hand.py
