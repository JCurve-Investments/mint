#!/usr/bin/env python3
"""Track E: how much of 'D loses to C' is the frozen prior, the funding assumption and the utility? Diagnostic only, not a tuned rule."""
import os, sys, json, copy; import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, H + "/../decision"); import evaluate as E; from decide import *; import phase2; H_DIR = os.path.dirname(os.path.abspath(__file__))
O = {}
for a in ("btc", "gold"):
    D0 = load(a); i0, i1 = phase2.window(D0); P0 = premium(a); rf = D0.rf / 365; O[a] = {"mean_tbill_pct": float(100 * D0.rf[i0:i1].mean()), "mean_funding_pct": float(36500 * D0.funding_daily[i0:i1].mean())}
    fund = {"registered": D0.funding_daily, "tbill+0.5%": rf + .005 / 365}
    for fn, f in fund.items():
        D = copy.copy(D0); D.funding_daily = f; M = risk_model(D, True); w0 = u3.base_signal(D) * np.nan_to_num(sim.vol_scale(D, u3.TARGET[a])); C = sim.run(D, w0, "C", band=.1); bh = sim.run(D, np.ones(len(w0)), "bh", band=.1)["net"][i0:i1]
        cases = {"registered": {}} if fn == "registered" else {}
        for sr, tau in ((.3, .3), (.3, .6), (.6, .3), (.6, .6)): cases[f"prior {sr}+-{tau}"] = (sr, tau)
        cases["registered prior, margin 0"] = "m0"; cases["registered prior, no shortfall cap"] = "cap"; o = {}
        for nm, c in cases.items():
            P = copy.deepcopy(P0); kw = {}
            if isinstance(c, tuple):
                for k in (0, 1, "pooled"): u = 1 / c[1] ** 2; P[k]["post"] = (c[0] * u + P[k]["raw"] * P[k]["years"]) / (u + P[k]["years"]); P[k]["sd"] = (u + P[k]["years"]) ** -.5
            elif c == "m0": kw = dict(margin=0.0)
            elif c == "cap": kw = dict(no_cvar=True)
            w, _ = decide(D, M, P, a, **kw); r = sim.run(D, w, nm, band=0.0); q = E.compare(D, r, C, bh, i0, i1, 11); m = sim.metrics(D, r)
            o[nm] = dict(post_on_off=[round(P[1]["post"], 2), round(P[0]["post"], 2)], cagr=m["cagr_pct"], sharpe=m["sharpe"], expo=m["exposure"], alpha_vs_C=q["alpha_pct"], ci90=q["ci90"], p=q["p_one_sided"], raw=q["raw_diff_pct"])
        m = sim.metrics(D, C); o["C"] = dict(cagr=m["cagr_pct"], sharpe=m["sharpe"], expo=m["exposure"]); O[a][fn] = o
json.dump(O, open(H_DIR + "/dec_check.json", "w"), indent=1, default=float)
for a in O:
    print(a, {k: v for k, v in O[a].items() if not isinstance(v, dict)})
    for f in ("registered", "tbill+0.5%"):
        for k, v in O[a][f].items(): print("  ", f, "|", k, v)
