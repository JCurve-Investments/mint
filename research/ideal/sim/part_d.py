"""Part D: can MINT's unmodified learner find a planted clue? usage: part_d.py <case> <first> <last>"""
import json, os, sys, types, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fast as F, sim, u3, hybrid as Hy
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
Db = sim.Data("btc"); days = Db.days; n = len(days); hist = np.nan_to_num(Db.ret_known); sd = hist.std()
ho = np.array([(d >= sim.DEV[0]) for d in days]); last2 = np.array([d.year >= 2023 and str(d) >= "2023-07-01" for d in days])

def ar1(rng, phi, k): 
    x = np.empty((n, k)); x[0] = rng.standard_normal(k); e = rng.standard_normal((n, k)) * math.sqrt(1 - phi ** 2)
    for t in range(1, n): x[t] = phi * x[t - 1] + e[t]
    return x

def one(case, seed):
    rng = np.random.default_rng([20261223, seed]); idx = np.empty(n, int); c = 0
    for t in range(n):
        c = rng.integers(0, n) if t == 0 or rng.random() < 1 / 28 else (c + 1) % n
        idx[t] = c
    r = hist[idx].copy(); clue = ar1(rng, .8, 1)[:, 0]; noise = ar1(rng, .95, 8)
    if case in ("D1", "D2"):
        r[1:] += {"D1": .0666, "D2": .1332}[case] * sd * clue[:-1]
    m1 = np.zeros(n)
    if case == "D3b":  # as registered: the clue says continue (+1) or reverse (-1); direction = clue x shock sign
        clue = np.zeros(n)
        for t in np.flatnonzero(rng.random(n) < 24 / 365):
            m = rng.choice([-1, 1]); follow = rng.choice([-1, 1]); r[t] += 2.5 * sd * m; clue[t:t + 10] = follow; m1[t:t + 10] = m
        r[1:] += .1218 * sd * (clue * m1)[:-1]
    if case == "D3":
        clue = np.zeros(n); s = 0
        for t in np.flatnonzero(rng.random(n) < 24 / 365):
            m = rng.choice([-1, 1]); follow = rng.choice([-1, 1]); r[t] += 2.5 * sd * m; clue[t:t + 10] = follow
        r[1:] += .1218 * sd * clue[:-1]
    r = np.maximum(r, -.9); r[0] = 0
    D = types.SimpleNamespace(asset="btc", cfg=Db.cfg, days=days, px=100 * np.cumprod(1 + r), decide=np.r_[False, np.ones(n - 1, bool)],
                              ret_known=np.r_[np.nan, r[1:]], ret_exec=np.r_[r[1:], np.nan], funding_daily=Db.funding_daily)
    ev = u3.ewma_vol(D); X = {"clue": ("quant", clue), "trend": ("quant", 2 * u3.base_signal(D) - 1)} | {f"n{j}": ("quant", noise[:, j]) for j in range(8)}
    if case == "D3b": X["shock"] = ("quant", m1)
    S = Hy.walk(D, X, list(X), "quarterly"); g = Hy.skill_gate(D, S)
    w, _ = Hy.positions(D, S, ev, gate=g); w0, _ = Hy.positions(D, S, ev, gate=np.zeros(n, bool)); w1, _ = Hy.positions(D, S, ev)
    net = lambda w: sim.run(D, w, "", band=.1)["net"][ho]
    a, b, u = net(w), net(w0), net(w1); q = np.isfinite(D.ret_exec) & np.isfinite(ev) & (np.arange(n) > 60)
    y = (D.ret_exec / ev)[q]; tt = lambda z: float(np.corrcoef(z[q], y)[0, 1] * math.sqrt(q.sum()))
    direct = max(abs(tt(x)) for _, x in X.values()); best = max(X, key=lambda k: abs(tt(X[k][1]))); inter = tt(clue * m1) if case == "D3b" else tt(clue)
    f = u3.fwd_returns(D, 5); sig = S["sig"]; m = np.isfinite(f) & ho & np.isfinite(S["mu_z"])
    return dict(t_clue=inter, direct_max=direct, direct_best_is_clue=best == "clue", open_last2=float(g[last2].mean()), open_dev=float(g[ho].mean()), gain=float((a - b).mean() * 36500), gain_ungated=float((u - b).mean() * 36500),
                base=float(b.mean() * 36500), ic_clue=float(np.corrcoef(clue[m], (f / sig)[m])[0, 1]), ic_model=float(np.corrcoef(S["mu_z"][m], (f / sig)[m])[0, 1]),
                top=bool(max(S["fits"][-1]["w"], key=lambda k: abs(S["fits"][-1]["w"][k])) == "clue"))

if __name__ == "__main__":
    case, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    json.dump([one(case, s) for s in range(a, b)], open(f"/tmp/w/{case}_{a}.json", "w"))
