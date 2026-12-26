#!/bin/bash
set -euo pipefail
mkdir -p /work/out
blender -b --factory-startup --python-exit-code 1 -P /work/src/bike.py
