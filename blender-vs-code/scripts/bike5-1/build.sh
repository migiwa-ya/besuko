set -eu
cd /work/src
g++ -O2 -std=c++20 bike.cpp -o /tmp/bike
mkdir -p /work/out
/tmp/bike > /work/out/model.obj
