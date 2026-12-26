set -eu
export OPENBLAS_NUM_THREADS=1
cd /work/src
mkdir -p ../out
/usr/bin/python3 hand.py
