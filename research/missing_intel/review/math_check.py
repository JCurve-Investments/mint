#!/usr/bin/env python3
"""Track A: own expected-value rule and own simulator. Is the test fair to the FORMULA, or does a bad probability decide it?"""
import os, sys, json, math; import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, H + "/../math"); from lib import Setup, sim, u3   # price panel, features and labels only
O = {}
def book(D, w, m=1.0):
    w = w.copy()
    n = len(w); h = np.zeros(n); net = np.zeros(n); vd = u3.ewma_vol(D) / math.sqrt(D.cfg["ppy"]); L = D.cfg["lag"]; r = np.nan_to_num(D.ret_exec)
    for i in range(1, n):
        if not D.decide[i]: w = w if w.flags.writeable else w.copy(); w[i] = h[i - 1]   # act on decision days only
        h[i] = w[i] if abs(w[i] - h[i - 1]) > .1 or (w[i] == 0 and h[i - 1] != 0) else h[i - 1]
        net[i] = h[i] * r[i] - abs(h[i] - h[i - 1]) * m * (D.cfg["fee"] + D.cfg["slip"] + D.cfg["vol_slip"] * np.nan_to_num(vd[i])) - h[i] * D.funding_daily[i]
    return net, h
def alpha(d, b, n=2000):
    f = lambda i: np.linalg.lstsq(np.c_[np.ones(len(i)), b[i]], d[i], rcond=None)[0][0] * 36500; r = np.random.default_rng(3); k = -(-len(d) // 20); a = [f((r.integers(0, len(d) - 19, k)[:, None] + np.arange(20)).ravel()[:len(d)]) for _ in range(n)]
    return dict(alpha=round(float(f(np.arange(len(d)))), 2), ci90=[round(float(x), 2) for x in np.quantile(a, [.05, .95])], p=round(float(np.mean(np.array(a) <= 0)), 3))
for a in ("btc", "gold"):
    s = Setup(a); D = s.D; sl = slice(s.i0, s.i1); fin = np.isfinite(s.p); W = np.full(len(s.p), np.nan); L = W.copy(); br = W.copy()
    for i, t in s.refit_map().items(): g = s.f[t]; W[i], L[i], br[i] = g[g > s.c].mean(), -g[g <= s.c].mean(), (g > s.c).mean()
    rules = {"C": np.ones(len(fin), bool), "U3ML": ~fin | (s.p >= .5), "EV_model_p": ~fin | (s.p * W - (1 - s.p) * L > s.c)}
    for lam in (.25, .5): q = lam * s.p + (1 - lam) * br; rules[f"EV_shrunk_p_{lam}"] = ~fin | (q * W - (1 - q) * L > s.c)
    rules["EV_past_win_rate"] = ~fin | (br * W - (1 - br) * L > s.c)
    N = {k: book(D, s.base * k_ * s.size) for k, k_ in rules.items()}; bh = book(D, np.ones(len(fin)))[0][sl]; on = (s.base > 0) & D.decide; on[:s.i0] = False; on[s.i1:] = False
    o = {k: dict(kept=round(100 * float(rules[k][on].mean()), 1), total=round(100 * float(np.prod(1 + v[0][sl]) - 1), 1), sharpe=round(float(v[0][sl].mean() / v[0][sl].std() * 365 ** .5), 2)) for k, v in N.items()}
    for k in list(rules)[2:]: o[k]["vs_C"] = alpha((N[k][0] - N["C"][0])[sl], bh); o[k]["vs_U3ML"] = alpha((N[k][0] - N["U3ML"][0])[sl], bh)
    q = on & fin & np.isfinite(s.y); y = s.y[q]; o["brier"] = dict(p=round(float(((s.p[q] - y) ** 2).mean()), 4), past=round(float(((br[q] - y) ** 2).mean()), 4), half=.25, corr=round(float(np.corrcoef(s.p[q], s.f[q])[0, 1]), 3))
    w_, l_ = s.f[q][y == 1].mean(), -s.f[q][y == 0].mean(); o["W_L_win"] = [round(float(v), 4) for v in (w_, l_, y.mean())]; O[a] = o
json.dump(O, open(H + "/math_check.json", "w"), indent=1); print(json.dumps(O))
