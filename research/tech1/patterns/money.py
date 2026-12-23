"""TECH-1 family E on Bitcoin and gold. usage: money.py (after the exam is opened)"""
import os, sys, json
sys.path.insert(0, "../../three")
from base3 import *
import base3
sys.path.insert(0, "."); import study as S, clones as K
from context import events
Rr = S.R; X = best()["2016-01-01":END - D]; print("days without a value, set to 0:", X.isna().sum().to_dict(), [str(d)[:10] for d in X.index[X.best.isna()][:4]]); X[["btc", "carry", "gold"]] = X[["btc", "carry", "gold"]].fillna(0); X["best"] = .5 * X.btc + .5 * X.carry + .5 * X.gold; PX = pd.read_parquet(f"{Rr}/panel.parquet"); a, Xa = events("practice"); b, Xb = events("target"); sc, _ = K.train("combined", a, Xa); cut = np.quantile(sc(a, Xa), 2 / 3); b["s"] = sc(b, Xb); tb = tbill()
def add(kind, H, like):
    p = PX[PX.m == ("BTCUSDT" if kind == "btc" else "GLD")].set_index("date").sort_index(); e = b[(b.kind == kind) & (b.s >= cut if like else True)]; w = pd.Series(0., p.index); idx = {d: i for i, d in enumerate(p.index)}
    for d, s in zip(e.date, e.dir): i = idx[d]; w.iloc[i:i + H] += s
    tv, ppy, c = (.4, 365, .001) if kind == "btc" else (.12, 252, .0005); w = .25 * w.clip(-2, 2) * np.minimum(tv / (p.vol * ppy ** .5), 1.); lag = 1 if kind == "btc" else 2; r = np.expm1(p.c.diff()).fillna(0); return (w.shift(lag).fillna(0) * r - c * w.shift(lag - 1).diff().abs().fillna(0)).reindex(X.index).fillna(0), len(e)
def rec(x): return dict(per_year=100 * (np.prod(1 + x) ** (365 / len(x)) - 1), sharpe=x.mean() / x.std() * 365 ** .5, worst_fall=100 * float((np.cumprod(1 + x) / np.maximum.accumulate(np.r_[1., np.cumprod(1 + x)])[1:] - 1).min()), by_year={int(y): round(100 * (np.prod(1 + v) - 1), 1) for y, v in x.groupby(x.index.year)})
O = {"baseline: best system": rec(X.best), "today's rules alone (Bitcoin and gold trend, half each)": rec(.5 * X.btc + .5 * X.gold)}
for n, like in (("technical", False), ("contextual", True)):
    for H in (10, 5, 20): (u, n1), (v, n2) = add("btc", H, like), add("gold", H, like); y = X.best + .5 * u + .5 * v; t = eqgain(X.best, y); O[f"{n}, {H} sessions"] = dict(**rec(y), test=t, since_2023=eqgain(X.best["2023":], y["2023":]), bitcoin_only=eqgain(X.best, X.best + .5 * u)["gain"], gold_only=eqgain(X.best, X.best + .5 * v)["gain"], events=[n1, n2], own_sharpe=[float(z.mean() / z.std() * 365 ** .5) for z in (u, v)])
for n, q in (("quantitative (value and trend blend)", "q3"), ("adaptive (learning over trend speeds)", "q7")):
    z = pd.read_parquet(f"{Rr}/quant_{q}.parquet").reindex(X.index).fillna(0); y = X.best + .5 * (z.btc - z.btc_ref) + .5 * (z.gold - z.gold_ref); O[n] = dict(**rec(y), test=eqgain(X.best, y), since_2023=eqgain(X.best["2023":], y["2023":]))
h = S.holm({k: O[k]["test"]["p"] for k in O if "test" in O[k] and "5 sess" not in k and "20 sess" not in k}); [O[k].__setitem__("holm", v) for k, v in h.items()]
x = X.best; O["share of the best 5 months in the baseline's profit"] = float(np.log1p(x).resample("MS").sum().nlargest(5).sum() / np.log1p(x).sum()); S.save("money", O)
for k, v in O.items(): print(k, json.dumps({a_: b_ for a_, b_ in v.items() if a_ != "by_year"} if isinstance(v, dict) else v, default=lambda q: round(float(q), 3))[:600])
