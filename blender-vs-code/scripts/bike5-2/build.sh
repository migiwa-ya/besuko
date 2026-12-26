set -e
cd /work/src
mkdir -p /work/out
g++ -O2 -std=c++20 bike.cpp -o /tmp/bicycle
/tmp/bicycle > /work/out/model.obj
