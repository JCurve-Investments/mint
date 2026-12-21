#!/usr/bin/env python3
"""Reporting-only fragility rows for HYB-1 (no change to rules or gates): per-year returns and the share of total log
growth from the best 1/3/5 holding episodes; wealth multiple with the best 5 episodes removed. Development period only."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import hybrid as Hy, phase2  # noqa: E402
out = {}
for a, nom in (("btc", "HYBF"), ("gold", "REGIME")):
    Hy.run_asset(a); C = Hy.CTX[a]; D, W, R = C["D"], C["W"], C["res"]
    i0, i1 = phase2.window(D)
    days = [d for d in D.days[i0:i1]]
    out[a] = {}
    for k in ("ORIG", "QNT", nom, "BH"):
        net = np.nan_to_num(R[k]["net"][i0:i1]); w = np.nan_to_num(W[k][0][i0:i1])
        lg = np.log1p(net)
        held = np.abs(w) > 1e-9
        eps, cur = [], None
        for i in range(len(lg)):
            if held[i]:
                cur = (cur or 0.0) + lg[i]
            elif cur is not None:
                eps.append(cur); cur = None
            if not held[i]:
                pass
        if cur is not None:
            eps.append(cur)
        eps = np.sort(np.array(eps))[::-1]; tot = lg.sum()
        yr = {}
        for y in sorted({d.year for d in days}):
            m = np.array([d.year == y for d in days]); yr[y] = round(100 * (np.exp(lg[m].sum()) - 1), 1)
        out[a][k] = dict(episodes=len(eps), wealth_x=round(float(np.exp(tot)), 2),
                         top_share_pct={n: round(100 * float(eps[:n].sum() / tot), 0) if tot > 0 else None for n in (1, 3, 5)},
                         wealth_x_without_top5=round(float(np.exp(tot - eps[:5].sum())), 2), per_year_pct=yr)
        print(a, k, json.dumps(out[a][k]))
json.dump(out, open(os.path.join(Hy.OUT, "fragility.json"), "w"), indent=1)
