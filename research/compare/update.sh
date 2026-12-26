#!/bin/sh
# One update: write down new decisions and finished days, then build the page's data file. Used by .github/workflows/compare.yml.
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
python3 -B feed.py || code=1
exit $code
