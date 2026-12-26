#!/bin/bash
set -eu
cd /work/src
mkdir -p /work/out
blender -b --factory-startup --python-exit-code 1 -P bike.py
