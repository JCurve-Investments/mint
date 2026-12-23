"""Review: independent recomputation of stage-2 results from raw prices + events only (own cleaning, volatility, outcome, group mean, trend regression, bootstrap).
From panel.parquet only (m, seg, i) -> date is used, to locate events."""
import os, sys, json, zlib, numpy as np, pandas as pd
R = os.environ["E8_RAW"] + "/tech1"; END = pd.Timestamp("2025-07-01"); rng = np.random.default_rng(123)
idx = pd.read_parquet(f"{R}/panel.parquet", columns=["m", "seg", "i", "date", "kind", "role", "liquid", "y10x", "vol"])
assert idx.date.max() < END
y = pd.read_parquet(f"{R}/yahoo.parquet"); c = pd.read_parquet(f"{R}/coins.parquet")
f = y.adj / y.c; y = pd.DataFrame(dict(m=y.m, date=y.date, o=y.o * f, h=y.h * f, l=y.l * f, c=y.adj)); c = c[["m", "date", "o", "h", "l", "c"]]
D = idx.merge(pd.concat([y, c]).drop_duplicates(["m", "date"]), on=["m", "date"], how="left").sort_values(["m", "seg", "i"]).reset_index(drop=True); del y, c
g = D.groupby(["m", "seg"], sort=False); L = np.log(D.c); r = L.groupby([D.m, D.seg], sort=False).diff()
# own volatility: exponentially weighted, half-life 30
v = np.sqrt((r ** 2).groupby([D.m, D.seg], sort=False).transform(lambda x: x.ewm(halflife=30, min_periods=30).mean())); K = [D.m, D.seg]; S = lambda x, n: x.groupby(K, sort=False).shift(n)
no = S(D.o, -1); nh, nl, nc = S(D.h, -1), S(D.l, -1), S(D.c, -1); good = (no > 0) & (no <= nh * 1.0001) & (no >= nl * .9999)
stale = ((D.o - S(D.c, 1)).abs() < 1e-9 * D.c).groupby(D.m).transform("mean") > .5
fill = np.where(good & ~stale, no, nc); D["raw"] = S(L, -10) - np.log(fill); D["y"] = (D.raw / (v * 10 ** .5)).clip(-6, 6)
D["grp"] = D.kind.map({"share": "share", "other": "other", "coin": "coin"}); D["yx"] = D.y - D.y.where(D.liquid).groupby([D.grp, D.date]).transform("mean")
k = D.yx.notna() & D.y10x.notna(); print("link of my outcome with theirs", np.corrcoef(D.yx[k], D.y10x[k])[0, 1], "vol", np.nanmax(np.abs(v / D.vol - 1)[D.i > 60]))
X = {}
for n in (5, 20, 60, 250): X[f"r{n}"] = ((L - S(L, n)) / (v * n ** .5)).clip(-6, 6)
ro = lambda s, n, fn, mp=None: getattr(s.groupby(K, sort=False).rolling(n, min_periods=mp or n), fn)().droplevel([0, 1]).sort_index()
hi, lo = ro(L, 250, "max", 100), ro(L, 250, "min", 100); X["fh"] = ((L - hi) / (v * 250 ** .5)).clip(-6, 6); X["fl"] = ((L - lo) / (v * 250 ** .5)).clip(-6, 6); X["vr"] = np.log(v / ro(r, 250, "std", 100))
pl = S(L, 1)
for n in (20, 55): X[f"h{n}"] = (L > ro(pl, n, "max")) * 1.; X[f"l{n}"] = (L < ro(pl, n, "min")) * 1.
X = pd.DataFrame(X); coin = D.kind == "coin"; cut = np.where(coin, np.datetime64("2022-01-01"), np.datetime64("2015-01-01")); pr = (D.role == "p") & (D.date.values < cut); ex = (D.role == "e") & (D.date.values >= cut); D["a"] = np.nan
def fit(rows, q): Z = np.c_[np.ones(rows.sum()), X[rows].values]; ok = np.isfinite(Z).all(1) & q[rows].notna().values; return np.linalg.lstsq(Z[ok], q[rows].values[ok], rcond=None)[0]
D["a_ex"] = np.nan
for kind in ("share", "other", "coin"):
    j = (D.kind == kind).values; b = fit(pr & j & D.liquid, D.yx); b2 = fit(ex & j & D.liquid, D.yx); Zj = np.c_[np.ones(j.sum()), X[j].fillna(0).values]; D.loc[j, "a"] = D.yx.values[j] - Zj @ b; D.loc[j, "a_ex"] = D.yx.values[j] - Zj @ b2
E = pd.read_parquet(f"{R}/events.parquet"); E = E[(E.keep2 == 1) & (E.t2 >= 0)].assign(i=lambda q: q.t2.astype(int)); NM = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/names.json")); COST = dict(share=.0005, other=.0004, coin=.0015)
Q = E.merge(D[ex & D.liquid], on=["m", "seg", "i"]); Q["w"] = Q.dir * Q.a; Q["wx"] = Q.dir * Q.yx; Q["wex"] = Q.dir * Q.a_ex; Q["net"] = 100 * (Q.dir * Q.raw - 2 * Q.kind.map(COST)); Q["gross_rel"] = np.nan
Q.to_parquet("/tmp/rev/Q.parquet"); D[["m", "seg", "i", "a", "yx", "raw"]].to_parquet("/tmp/rev/mine.parquet")
def bt(x, per, B=5000):
    x = x.dropna(); u = pd.factorize(per[x.index])[0]; n = np.bincount(u); s = np.bincount(u, x); i = rng.integers(0, len(n), (B, len(n))); z = s[i].sum(1) / n[i].sum(1); m = x.mean(); return f"{m:+.4f} se {z.std():.4f} p {(z - m >= m).mean():.4f}"
mo, qu = Q.date.dt.strftime("%Y%m"), Q.date.dt.to_period("Q").astype(str)
for nm, s in [("ALL 16", (Q["pat"] < 16) & (Q.brk == 1))] + [(NM[p], (Q["pat"] == p) & (Q.brk == 1)) for p in (0, 4, 7, 8, 14)] + [("plain breakouts", (Q["pat"] >= 16) & (Q.brk == 1))]:
    q = Q[s]; sg = -1 if "wrong" in nm else 1; print(f"\n{nm}: n {q.w.notna().sum()}\n  trend-corrected   {bt(sg * q.w, mo)}  quarters: {bt(sg * q.w, qu)}\n  regression fitted IN exam {bt(sg * q.wex, mo)}\n  no trend corr.    {bt(sg * q.wx, mo)}\n  net %             {bt(sg * q.net, mo)}")
    if nm == "ALL 16":
        for kd in ("share", "other", "coin"):
            z = q[q.kind == kd]; print("   ", kd, "n", z.w.notna().sum(), "| a", bt(z.w, mo), "| no corr", bt(z.wx, mo), "| net%", bt(z.net, mo), "| cost in vol units", round(float((2 * COST[kd] / (z.vol * 10 ** .5)).mean()), 4))
        u = q.drop_duplicates(["m", "date", "dir"]); print("   one row per market-day-direction n", len(u), bt(u.w, mo))
