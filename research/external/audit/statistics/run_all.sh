#!/bin/sh
# Rebuild results.json. Needs the caches of rebuild_mint and rebuild_reserves and /tmp/ext/series_daily.csv. About two minutes.
A=$(cd "$(dirname "$0")" && pwd); mkdir -p /home/user/run/statistics /tmp/ext/statistics; cd /home/user/run/statistics; export PYTHONPATH=$A PYTHONDONTWRITEBYTECODE=1
python3 $A/vec.py && python3 $A/s1_drawdown.py s1.json >/dev/null && python3 $A/s1b_marking.py s1b.json >/dev/null && python3 $A/s2_trials.py s2.json $A/grid_972.csv >/dev/null && python3 $A/s3_errors.py s3.json >/dev/null && python3 $A/s4_stationary.py s4.json >/dev/null && python3 $A/s56_power_many.py s56.json >/dev/null && python3 $A/s7_map.py s7.json >/dev/null
python3 -c "import json;json.dump({k:json.load(open(f+'.json')) for k,f in (('1_drawdown','s1'),('1b_marking_and_funds','s1b'),('2_trials','s2'),('3_error_bars','s3'),('4_stationarity','s4'),('5_6_power_and_many_tests','s56'),('7_redrawn_history','s7'))},open('$A/results.json','w'),indent=1)"
