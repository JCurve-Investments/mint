#!/bin/bash
cd /tmp/work/early; export E8_RAW=/tmp/e8/raw ENGINE_ROOT=/home/user/wt/ll06yn TRY=3 OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1; exec python3 /home/user/mint/research/p226/teams/early/code/"$@"
