#!/usr/bin/env python3
"""D1 headline from the published cycles; D4 rebuilt from raw prices. (The D3 release-calendar control is in d3_check.py.)"""
import json, os, sys, math; import numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); O = {}
Y = pd.read_pickle("/tmp/mi1/missing_info/yahoo.pkl"); g = Y["adj"]["GLD"].dropna(); v = Y["close"]["^GVZ"].dropna(); r = np.log(g).diff(); d = g.index[g.index >= v.index[0]]; x = []; y = []
for i in range(0, len(d) - 21, 21):
    k = v.asof(d[i]); s = 100 * math.sqrt((r.loc[d[i + 1]:d[i + 21]] ** 2).mean() * 252); x.append((k * k - min(s, 2.5 * k) ** 2) / (2 * k)); y.append(d[i])
x = np.array(x); t = lambda z: [len(z), round(float(z.mean()), 3), round(float(z.mean() / z.std(ddof=1) * len(z) ** .5), 2)]
O["D4 gross, n mean t"] = t(x); O["D4 net 1pt"] = t(x - 1); yr = pd.DatetimeIndex(y).year; O["D4 net without 2009"] = t((x - 1)[yr != 2009]); O["D4 net from 2010"] = t((x - 1)[yr >= 2010]); O["D4 net from 2019"] = t((x - 1)[yr >= 2019])
c = pd.read_csv(H + "/../missing_info/out_shortvol_cycles.csv"); p = c.pnl.values; O["D1"] = t(100 * p); O["D1 since 2021-03"] = t(100 * p[c.entry >= "2021-03"]); q = c[c.mint21.notna()]; z = np.where(q.mint21 > q.iv, -q.pnl, 0) * 100; O["D2"] = t(z); O["D2 since 2021-03"] = t(z[q.entry >= "2021-03"])
print(json.dumps(O, indent=1)); json.dump(O, open(H + "/d14_check.json", "w"), indent=1)
