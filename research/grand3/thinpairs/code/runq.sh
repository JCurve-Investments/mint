#!/bin/bash
# waits for each month's scan, then reads its trades
for m in "$@"; do for i in $(seq 400); do [ -s /home/user/w/data/r3/thinpairs/scan_$m.parquet ] && break; sleep 10; done; date +%T; python3 -W ignore ticks.py $m; done
