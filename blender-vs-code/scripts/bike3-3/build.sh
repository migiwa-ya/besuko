#!/bin/bash
set -eu
mkdir -p /work/out
cd /work/src
blender -b --factory-startup --python-exit-code 1 -P bike.py
