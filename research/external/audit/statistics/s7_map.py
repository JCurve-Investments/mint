"""Part 7 helper. Range of growth and worst fall of each headline account when the same history is drawn again in blocks."""
import sys, json, numpy as np, pandas as pd
from vec import *
from s3_errors import reserves_daily
s = pd.read_csv("/tmp/ext/series_daily.csv", index_col=0, parse_dates=True); assert s.index.max() < e.CUT; r = reserves_daily().reindex(s.index)
A = {"Best MINT": s.best_mint, "200-day rule": s.rule200, "60% 200-day rule + 40% regulated reserve": .6 * s.rule200 + .4 * (s.tbill + r.regulated), "60% 200-day rule + 40% crypto reserve": .6 * s.rule200 + .4 * (s.tbill + r.crypto), "60% MINT + 40% T-bills": .6 * s.best_mint + .4 * s.tbill, "60% 200-day rule + 40% T-bills": .6 * s.rule200 + .4 * s.tbill}
g = np.random.default_rng(0); O = {}
for w in (LONG, SHORT, ("2022-01-01", "2025-06-26")):
    for k, x in A.items():
        x = x[w[0]:w[1]].to_numpy()
        if np.isnan(x).any(): continue
        o = dict(growth=round(growth(x), 1), fall=round(fall(x), 1))
        for L in (30, 91, 182): Z = np.stack([x[blocks(g, len(x), L)] for _ in range(1500)], 1); f, q = fall(Z), growth(Z); o[f"{L}-day blocks"] = dict(growth_10_90=np.percentile(q, [10, 90]).round(1).tolist(), fall_middle=round(float(np.median(f)), 1), fall_worst_tenth=round(float(np.percentile(f, 10)), 1), chance_deeper_than_past=round(float((f < o["fall"]).mean()), 2))
        O[f"{k}, {w[0][:4]} on"] = o
json.dump(O, open(sys.argv[1], "w"), indent=1)
for k, v in O.items(): print(k, v)
