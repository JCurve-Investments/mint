#!/bin/bash
# $1 = kind (stable/hard); waits for each month's scan
k=$1; shift; for m in "$@"; do for i in $(seq 600); do [ -s /home/user/w/data/r3/thinpairs/state_$m.npz ] && [ -s /home/user/w/data/r3/thinpairs/scan_$m.parquet ] && break; sleep 10; done; date +%T; python3 -W ignore ticks.py $k $m; done
