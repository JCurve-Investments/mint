"""Improved measure (HAR) against the simpler three-day measures on past data, to 30 June 2025. Shown, not a counted test: these days were used before. usage: history.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f"{HERE}/../news_vol")
from nv import *
HERE = os.path.dirname(os.path.abspath(__file__))
KEEP = dict(today="MINT today (20-day)", HAR="improved", fade3="three-day, fading (half-life 3 days)", flat3="three-day, plain mean")
def table(s, b):
    d = daily(s); X = feats(d); F = dict(today=ewma(d), fade3=d.v_1.ewm(halflife=3, min_periods=30).mean(), flat3=d.v_1.rolling(3).mean()); F["HAR"] = pd.Series(lin(X.values, b), d.index) if s in COINS else yearly(d, X, 2019 if s == "BTC" else 2010)
    return d, pd.DataFrame({k: level(F[k], d.rv) for k in KEEP})
b = frozen(); O = {}; Q = {}; M = {}
for s in COINS + ["BTC", "GOLD"]:
    d, f = table(s, b); a = "2022-04-01" if s in COINS else "2020-01-01"; k = f.notna().all(axis=1) & d.rv.notna() & (f.index >= a); y, rv, f1 = d.ret[k], d.rv[k], f[k]
    q = f1.apply(lambda v: rv / v - np.log(rv / v) - 1); m = pd.DataFrame({n: miss(d, f[n])[a:].abs() for n in KEEP}).dropna(); r = {n: dict(monthly_miss=float(m[n].mean()), daily_loss=float(q[n].mean())) for n in KEEP}
    for n in KEEP:
        z = d.ret / f[n] ** .5; L = pd.DataFrame(limits(z), z.index)[k]; g = L[2].notna(); r[n]["breaches_99"] = int((y[g] <= (L[2] * f1[n] ** .5)[g]).sum()); r[n]["expected"] = round(.01 * int(g.sum()), 1)
    O[s] = r; Q[s], M[s] = q, m
H = {}
for ref in ("fade3", "flat3", "today"):
    for nm, G in (("nine coins", COINS), ("BTC", ["BTC"]), ("GOLD", ["GOLD"])):
        x = pd.DataFrame({s: Q[s][ref] - Q[s].HAR for s in G}).mean(axis=1).dropna(); t = mean_test(x.values, 1, 60); u = pd.DataFrame({s: M[s][ref] - M[s].HAR for s in G}).mean(axis=1); w = mean_test(u.values, 1, 3)
        se = t["se"] / 100; H[f"improved better than {ref}, {nm}"] = dict(daily_loss=t["mean"] / 100, se=se, days=len(x), months_miss=w["mean"] / 100, miss_se=w["se"] / 100, markets_better=int(sum((Q[s][ref] - Q[s].HAR).mean() > 0 for s in G)), of=len(G), chance_to_see_it_in_365_days=power(t["mean"] / 100, se * (len(x) / 365) ** .5))
C = {n: {j: float(np.mean([O[s][n][j] for s in COINS])) for j in O["BTC"][n]} for n in KEEP}; save(HERE, "history", dict(names=KEEP, nine_coins=C, BTC=O["BTC"], GOLD=O["GOLD"], head_to_head=H))
