#!/bin/bash
set -eu
cd /work/src
mkdir -p ../out
exe=$(mktemp)
trap 'rm -f "$exe"' EXIT
g++ -O2 -std=c++20 hand.cpp -o "$exe"
"$exe" > ../out/model.obj
