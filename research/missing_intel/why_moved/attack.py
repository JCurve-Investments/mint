#!/usr/bin/env python3
"""MI-1 Track C: attack the one nominal result (B3 THIN) and threshold sensitivity. All secondary, never a pass."""
import json, os, sys
import numpy as np, pandas as pd
import events as E, design as D
sys.argv = ["x"]; import run as R  # noqa: E402
o = {}; F3, F2 = D.SPEC["B3"][3], D.SPEC["B2"][3]
def prep(b, p): b["fr"] = R.btc_fwd(b, p); b["y"] = b.s * b.fr / (b.sig * 24 ** .5); return b
b, h, p = D.btc(); b = prep(b, p); e = b[b.hasoi]; T = e[e.THIN]
o["leave_one_year_out"] = {int(y): R.quick(e[e.index.year != y], F3, e.y) for y in sorted(set(e.index.year))}
x = e.drop(T.y.nsmallest(5).index); o["drop_5_best_reversals"] = R.quick(x, F3, x.y)
for k in (1, 3, 10): x = e.drop(T.y.abs().nlargest(k).index); o[f"drop_{k}_largest_thin"] = R.quick(x, F3, x.y)
x = e.copy(); r = x.y.rank(pct=True) - .5; o["rank_outcome"] = R.quick(x, F3, r)
o["thin_against_NOID_only"] = R.quick(e[e.THIN | e.NOID], ["THIN"], e.y)
for q in (.5, .7, .85, 1.15, 1.3, 1.5): x = e.copy(); x["THIN"] = x.relv < q; o[f"volume_cut_{q}"] = R.quick(x, F3, x.y)
x = e.copy(); x["VOLZ"] = (x.relv - x.relv.mean()) / x.relv.std(); X = D.mat(x, ["VOLZ", "INFO", "FORCED"]); bs = [R.ols1(X[i], x.y.values[i]) for i in R.blocks(len(x), 5, 2000, np.random.default_rng(R.SEED))]
o["continuous_log_volume_per_sd"] = dict(coef=float(R.ols1(X, x.y.values)), ci90=[float(q) for q in np.quantile(bs, [.05, .95])])
c = R.sim.ASSETS["btc"]
def fade(q, d=5): 
    q = q.copy(); fr = R.btc_fwd(q, p, d); return R.mean_ci(-q.s * (np.exp(fr) - 1) - 2 * (c["fee"] + c["slip"] + c["vol_slip"] * q.sig * 24 ** .5))
o["fade_THIN_only_net_before_funding"] = {**{f"delay{d}": fade(T, d) for d in (1, 5, 15, 60)}, "half1": fade(T[T.half == 1]), "half2": fade(T[T.half == 2]), "gross_bp": float(-1e4 * (T.s * T.fr).mean())}
fl = b[~(b.THIN | b.INFO)]; fr = fl.fr; o["follow_everything_not_thin_not_info_net"] = R.mean_ci(fl.s * (np.exp(fr) - 1) - 2 * (c["fee"] + c["slip"] + c["vol_slip"] * fl.sig * 24 ** .5))
o["regulatory_n10"] = dict(up=int((b.s[b.REGUL] > 0).sum()), y=[round(float(v), 2) for v in b.y[b.REGUL]], dates=[str(t.date()) for t in b.index[b.REGUL]])
sd = {k: (v["ci90"][1] - v["ci90"][0]) / 3.29 for k, v in json.load(open(f"{D.OUT}/results.json"))["tests"].items() if "coef" in v}
o["realised_se_and_mde"] = {k: dict(se=v, mde_p05=2.49 * v, mde_campaign=3.68 * v) for k, v in sd.items()}
# events needed (same class share) for the smallest coefficient that would matter: 0.15 forward-SD units, about 0.45% for BTC and 0.33% for gold
n = {k: v["n"] for k, v in json.load(open(f"{D.OUT}/results.json"))["tests"].items() if "coef" in v}
o["moves_needed_for_0.15"] = {k: dict(p05=int(n[k] * (2.49 * sd[k] / .15) ** 2), campaign=int(n[k] * (3.68 * sd[k] / .15) ** 2)) for k in sd}
o["threshold"] = {}
for z in (2.5, 3.5, 4.0):
    E.Z_BTC = z; q, _, _ = D.btc(); q = prep(q, p); q = q[q.hasoi]; o["threshold"][f"btc_z{z}"] = dict(B1=R.quick(q, D.SPEC["B1"][3], q.y), B2=R.quick(q, F2, q.y), B3=R.quick(q, F3, q.y))
for z in (1.0, 2.0):
    D.Z_GOLD = z; g, gd = D.gold(); y = g.s * R.gold_fwd(g, gd) / (g.sig * 5 ** .5); o["threshold"][f"gold_z{z}"] = {k: R.quick(g, D.SPEC[k][3], y) for k in ("G1", "G2")}
json.dump(o, open(f"{D.OUT}/attack.json", "w"), indent=1, default=float)
for k, v in o.items():
    print("##", k)
    for a, w in (v.items() if isinstance(v, dict) else []): print("  ", a, json.dumps(w, default=float)[:330])
