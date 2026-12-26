set -e
export OPENBLAS_NUM_THREADS=1
cd /work/src
mkdir -p /work/out
/usr/bin/python3 hand.py
