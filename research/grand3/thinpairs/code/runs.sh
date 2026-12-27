#!/bin/bash
# after the design scan with process id $1 has finished: scan further months
p=$1; shift; while kill -0 $p 2>/dev/null; do sleep 5; done; python3 -W ignore scan.py "$@"
