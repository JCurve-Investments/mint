#!/bin/bash
# get.sh SYMBOL ; months 2017-08..2025-06, resumable, one raw file at a time, deleted after use
S=$1; B=https://data.binance.vision/data/spot/monthly/aggTrades/$S; R=/tmp/tape/raw; O=/tmp/tape/red; LOG=/tmp/tape/$S.csv; only=$2
for y in 2017 2018 2019 2020 2021 2022 2023 2024 2025; do for m in 01 02 03 04 05 06 07 08 09 10 11 12; do M=$y-$m
 [[ $M < 2017-08 || $M > 2025-06 ]] && continue; [[ -n $only && $M != $only ]] && continue; [[ -f $O/$S-$M.ok ]] && continue
 F=$S-aggTrades-$M.zip; a=$(date +%s.%N)
 for try in 1 2 3 4; do curl -sS --fail --retry 3 -o $R/$F $B/$F && curl -sS --fail --retry 3 -o $R/$F.sum $B/$F.CHECKSUM && [[ $(cut -d' ' -f1 $R/$F.sum) == $(sha256sum $R/$F | cut -d' ' -f1) ]] && break; echo "$M retry $try"; sleep 5; [[ $try == 4 ]] && exit 1; done
 b=$(date +%s.%N); L=$(unzip -p $R/$F | /tmp/tape/red_bin $O/$S-$M.bin); [[ ${PIPESTATUS[0]} == 0 && -n $L ]] || { echo "$M FAILED"; exit 1; }
 c=$(date +%s.%N); z=$(stat -c %s $R/$F); echo "$M,$z,$L" >> $LOG; touch $O/$S-$M.ok; rm -f $R/$F $R/$F.sum; echo "$M bytes $z down $(awk "BEGIN{print $b-$a}") reduce $(awk "BEGIN{print $c-$b}")"
done; done; echo DONE
