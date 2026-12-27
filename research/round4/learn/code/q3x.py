"""Attacks on Q3's coin result (after the look, marked so): half A's late years, a day's delay, dearer trading, contracts with their funding, without the one signal that carried it"""
from q3 import *
ch = eval(json.load(open(OUT + "/q3_A.json"))["chosen"]["share"]); O = {}
def perps(k):
    p = pd.read_parquet(f"{RAW}/income/perp.parquet"); p["date"] = pd.to_datetime(p.date); p = p[p.date < END]; f = pd.read_parquet(f"{RAW}/income/funding.parquet"); f["date"] = pd.to_datetime(f.t, unit="s").dt.normalize(); f = f[f.date < END]; C = p.pivot(index="date", columns="s", values="c").astype(float); V = p.pivot(index="date", columns="s", values="qv").astype(float); F = f.groupby(["date", "s"]).f.sum().unstack().reindex(C.index).reindex(columns=C.columns).fillna(0); r = (C / C.shift(1) - 1); r = r.where(r < 2, 0.) - F.where(r.notna()); nm = lambda s: s[4:] if s.startswith("1000") and not s.startswith("1000000") else s; keep = [c for c in C if (nm(c) in k)]; return r[keep], V[keep], C[keep]
def late(R, V, c, u, delay=0, mult=1., drop=None, cost=.0015):
    Z, s = signals(R, V, c, u, 365, 7)
    if delay: Z = np.concatenate([np.zeros_like(Z[:, :delay]), Z[:, :-delay]], 1)
    if drop is not None: Z = Z.copy(); Z[drop] = Z[1]                      # replaced by a copy of another signal
    X, G = experts(Z, s, R, u, 365, 7, mult, cost); ok = np.flatnonzero((X != 0).sum(1) >= NS)[0]; X, G, ix = X[ok:], G[ok:], R.index[ok:]; g = weeks(X, 7); P = learner("share", g, ch); l = np.asarray(ix >= "2022-01-01"); x = run(P, X, G, cost * mult, 7)[l]; b = run(np.ones_like(P) / NS, X, G, cost * mult, 7)[l]; e = ~l; f = run(np.repeat(fitz(X[e])[None], len(g), 0), X, G, cost * mult, 7)[l] if e.sum() > 200 else b
    y = ix[l].year; return {"less cash": eq(x, 0 * x, 365), "less equal mix": eq(x, b, 365), "less fitted once": eq(x, f, 365), "low volume alone": eq(X[l][:, 6], 0 * x, 365), "learner by year": {int(q): sh(x[y == q], 365) for q in np.unique(y)}, "low volume by year": {int(q): sh(X[l][:, 6][y == q], 365) for q in np.unique(y)}, "average weight late": dict(zip(SIG, P[-int(l.sum() / 7):].mean(0)))}
for h in ("A", "B", "both"):
    R, V, c, u, *_ = panel("coin", h); O[h] = late(R, V, c, u)
    O[h + ", a day late"] = late(R, V, c, u, 1); O[h + ", double cost"] = late(R, V, c, u, 0, 2.); O[h + ", without low volume"] = late(R, V, c, u, 0, 1., 6)
    r, v, cc = perps(set(R.columns)); up = v.rolling(30, min_periods=20).mean().gt(1e6) & (r.notna().cumsum() > 90); O[h + ", contracts with funding"] = late(r, v, cc, up); O[h + ", contracts"] = r.shape[1]
show_(O); save("q3_attacks", O)
