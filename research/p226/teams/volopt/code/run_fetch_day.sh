cd /tmp/work/volopt
for y in 2020 2021 2022 2023 2024 2025; do for a in BTC ETH; do
 s=$y-01-01; e=$y-12-31; [ $y = 2025 ] && e=2025-06-28
 [ -f /tmp/e8/raw/volopt/day/opt_${a}_$y.json ] || python3 /home/user/mint/research/p226/teams/volopt/code/fetch_day.py $a $s $e
done; done
