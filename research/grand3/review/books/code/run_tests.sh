#!/bin/sh
# usage: run_tests.sh <scratch folder>: builds the patch, applies it with patch(1) to a clean copy of the frozen files, runs all tests there
set -e; H=$(cd "$(dirname "$0")" && pwd); W=$1; mkdir -p $W; python3 -B $H/make_patch.py $W; rm -rf $W/clean; mkdir -p $W/clean/research/grand3/forward_mix; cp $H/../../../forward_mix/*.py $H/../../../forward_mix/*.md $W/clean/research/grand3/forward_mix/
cd $W/clean; patch -p1 -s < $H/../forward_mix.patch; cd research/grand3/forward_mix; python3 -B test_mix.py | tail -${2:-60}
