#!/bin/bash
cd /tmp/run/learn; export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 NUMBA_CACHE_DIR=/tmp/run/learn/nb PYTHONDONTWRITEBYTECODE=1
time python3 /home/user/mint/research/round4/learn/code/"$@"
