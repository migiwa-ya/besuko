set -eu
cd /work/src
g++ -O2 -std=c++20 hand.cpp -o /tmp/hand
mkdir -p /work/out
/tmp/hand >/work/out/model.obj
