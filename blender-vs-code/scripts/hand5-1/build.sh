#!/bin/bash
set -eu
cd /work/src
g++ -O2 -std=c++20 hand.cpp -o /tmp/sculpt
mkdir -p /work/out
/tmp/sculpt > /work/out/model.obj
