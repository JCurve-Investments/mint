#!/bin/bash
# as py.sh, but the data folder is a private copy of links that also holds the order-book depth file and the finished skew table
cd /tmp/work/volopt; E8_RAW=/tmp/work/volopt/raw8 ENGINE_ROOT=/home/user/wt/ll06yn TRY=3 OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 PYTHONPATH=/home/user/mint/research/p226:/home/user/mint/research/p226/teams/volopt/code exec python3 -B "$@"
