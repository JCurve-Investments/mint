"""Review: Q4 (partial trading) and Q6 (52-week high) rebuilt with plain loops on the exam panel; their group/repair rules re-coded. Compared with quant/out/exam.json."""
import os, json, numpy as np, pandas as pd
R = os.environ["E8_RAW"] + "/tech1"; HERE = os.path.dirname(os.path.abspath(__file__)); y = pd.read_parquet(f"{R}/yahoo.parquet"); y = y[(y.kind == "other") & (y.role == "e") & (y.adj > 0)]; assert y.date.max() < pd.Timestamp("2025-07-01")
pr = json.load(open(f"{HERE}/../quant/out/practice.json")); W = pr["weights"]; K = pr["k4"]; T = json.load(open(f"{HERE}/../quant/out/exam.json"))["tests"]; print("k4", K, "weights", W)
grp = lambda m: "fx" if m.endswith("=X") or m in ("6C=F", "6S=F", "6N=F", "6M=F", "ZF=F", "ZT=F") else "com" if m.endswith("=F") else "eq"
B = {n: {} for n in ("ref", "q4", "q6", "always")}
for m, g in y.groupby("m"):
    p = g.set_index("date").adj.sort_index()
    for _ in range(2): r = np.log(p).diff(); s = r.ewm(halflife=40, min_periods=30).std().shift(1); bad = (r.abs() > 6 * s) & (r.abs() > .03) & ((r + r.shift(-1)).abs() < .3 * r.abs()); p = p.where(~bad, p.shift(1))
    r = np.expm1(np.log(p).diff().clip(-.3, .3).fillna(0)); p = (1 + r).cumprod(); v = np.sqrt((r.iloc[1:] ** 2).ewm(alpha=.06, min_periods=30).mean()).reindex(p.index)
    u = v.expanding(60).median(); size = (.8 * u / v).clip(upper=1).fillna(0); yv = v * 252 ** .5
    tr = (p.rolling(50).mean() > p.rolling(200).mean()).astype(float); hi = p.rolling(252).max(); near = (np.log(hi / p) < .5 * yv).astype(float).where(hi.notna(), tr); fee = .0004 if "=" in m else .0005
    for n, f, k in (("ref", tr, 0), ("q4", tr, K), ("q6", near, 0), ("always", tr * 0 + 1., 0)):
        h = np.zeros(len(p)); old = 0.; was = False; w = (f * size).values; on = f.values > 0
        for i in range(len(p)):
            if k: old = old + k * (w[i] - old)
            elif abs(w[i] - old) > .2 or on[i] != was: old = w[i]
            was = on[i]; h[i] = old
        h = pd.Series(h, p.index); c = h.diff().abs().fillna(h.abs()) * fee; B[n][m] = (h.shift(2) * r - c.shift(1)) * (.1 / 252 ** .5 / u).shift(2)
O = {}
for n in B: X = pd.DataFrame({g: pd.DataFrame({m: s for m, s in B[n].items() if grp(m) == g}).mean(axis=1) for g in W}).fillna(0); X = X[X.index.dayofweek < 5]; O[n] = sum(X[g] * W[g] for g in W)["2015-01-01":]
S = lambda x: x.mean() / x.std() * 252 ** .5
for n in ("q4", "q6", "always"): print(n, "mine", round(10 * (S(O[n]) - S(O["ref"])), 2), "theirs", round(T[n]["gain"], 2) if n in T else None, "| Sharpe", round(S(O["ref"]), 3), round(S(O[n]), 3))
