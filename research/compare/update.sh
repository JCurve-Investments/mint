#!/bin/sh
# One update: write down new decisions and finished days, then build the pages' data file. Used by .github/workflows/compare.yml and by the scheduled task.
cd "$(dirname "$0")" || exit 1
mkdir -p feed
if [ -f forward/log/frozen.json ]; then
  python3 -B forward/compare.py run > feed/last_run.txt 2>&1
  code=$?
else
  echo "not started" > feed/last_run.txt
  code=0
fi
cat feed/last_run.txt
if [ -f early/log/frozen.json ]; then                 # the early run and the one-market accounts; a fault here never touches the official test
  { timeout 240 python3 -B early/early.py run early && timeout 120 python3 -B early/show.py early; timeout 240 python3 -B early/early.py run official && timeout 120 python3 -B early/show.py official; } > feed/last_early.txt 2>&1
  cat feed/last_early.txt
  grep -q STOP feed/last_early.txt && code=1
fi
python3 -B feed.py || code=1
exit $code
