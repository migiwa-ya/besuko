#!/bin/bash
set -eu
cd /work/src
exe=$(mktemp)
trap 'rm -f "$exe"' EXIT
g++ -O2 -std=c++20 main.cpp -o "$exe"
mkdir -p ../out
"$exe" > ../out/model.obj
