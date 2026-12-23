#!/bin/bash
export ENGINE_ROOT=/home/user/wt/ll06yn TRY=3 OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 E8_RAW=/tmp/e8/raw; cd /home/user/wt/e8/research/edge1/inv2 && timeout ${T:-118} python3 "$@" 2>&1 | grep -v Warning
