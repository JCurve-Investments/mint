"""Review: take B4's exam link apart (scores from chk_picture.py)."""
import os, sys; sys.path.insert(0, "/home/user/mint/research/tech1/patterns"); os.chdir("/tmp/rev")
from context import *
D = pd.read_parquet("/tmp/rev/pic.parquet"); mo = D.date.dt.strftime("%Y%m").values; D["s"] = D[[c for c in ("s0", "s1") if c in D]].mean(axis=1); f = lambda s, y=None, k=None: (lambda r: f"{r['link']:+.4f} se {r['se']:.4f} p {r['p']:.4f}")(link(np.asarray(s)[k if k is not None else slice(None)], (D.ya.values if y is None else y)[k if k is not None else slice(None)], mo[k if k is not None else slice(None)], 2000))
print("pooled", f(D.s), "| seed0", f(D.s0), "| seed1", f(D.s1) if "s1" in D else ""); print("no trend correction (y10x)", f(D.s, D.y10x.values))
for g in ("share", "other", "coin"): k = (D.kind == g).values; print(g, k.sum(), f(D.s, None, k), "| no corr", f(D.s, D.y10x.values, k))
dm_ = lambda s, by: s - s.groupby(by).transform("mean")
print("inside each day and group:", f(dm_(D.s, [D.kind, D.date])), "| score minus the market's own average score:", f(dm_(D.s, D.m)), "| market average score only:", f(D.groupby("m").s.transform("mean")))
C = ["r1", "loc", "r5", "r20", "r60", "r250", "from_high", "from_low", "vol_ratio", "vol_break", "turn50", "vol", "high20", "low20", "novol", "flatbar"]; Z = D[C].astype(float).fillna(0); Z = pd.concat([Z, pd.get_dummies(D.kind).astype(float)], axis=1); Z = (Z.rank() / len(Z) - .5).values; r = rankdata(D.s) / len(D); b = np.linalg.lstsq(np.c_[np.ones(len(Z)), Z], r, rcond=None)[0]; fitv = np.c_[np.ones(len(Z)), Z] @ b
print("share of score explained by simple facts R2", 1 - (r - fitv).var() / r.var(), "| rest:", f(r - fitv), "| explained part:", f(fitv)); print("rank links of score:", {c: round(float(spearmanr(D.s, D[c], nan_policy='omit')[0]), 2) for c in C})
for c in ("r1", "loc"): print("simple", c, "reversal:", f(-D[c]))
print("years", {y: round(float(spearmanr(D.s[k], D.ya[k], nan_policy='omit')[0]), 3) for y in range(2015, 2026) for k in [(D.date.dt.year == y).values]})
q = D[D.raw10.notna()].copy(); q["cost"] = q.kind.map(COST) * 100; q["m_"] = q.date.dt.strftime("%Y%m")
for nm, s in (("as reported", q.s), ("minus market average score", dm_(q.s, q.m)), ("rest after simple facts", pd.Series(r - fitv, D.index)[q.index])):
    k = s.groupby([q.date, q.kind]).rank(pct=True); u = q[(k > .9) | (k <= .1)].copy(); sg = np.where(k[u.index] > .9, 1, -1); u["g"] = sg * 100 * u.raw10; u["n"] = u.g - 2 * u.cost; z = u.groupby(["kind", "date"])[["g", "n"]].mean(); out = {}
    for g in ("share", "other", "coin"): x = z.loc[g].dropna(); mm = pd.Series(x.index).dt.strftime("%Y%m").values; a, b_ = boot(x.g.values, mm, 3000), boot(x.n.values, mm, 3000); out[g] = f"gross {a['mean']:+.3f} net {b_['mean']:+.3f} se {b_['se']:.3f} p {b_['p']:.3f}"
    print(nm, out)
o = D[D.kind == "other"].copy(); o["cls"] = np.where(o.m.str.startswith("^"), "index", np.where(o.m.str.endswith("=X"), "fx", np.where(o.m.str.endswith("=F"), "future", "fund"))); k = o.s.groupby(o.date).rank(pct=True); print("other: average score rank and best/worst tenth share by class", o.assign(k=k, hi=k > .9, lo=k <= .1, ya_=o.ya, x=o.y10x).groupby("cls")[["k", "hi", "lo", "ya_", "x"]].mean().round(3).to_dict())
for g in ("fund", "index", "fx", "future"): kk = np.zeros(len(D), bool); kk[np.flatnonzero((D.kind == "other").values)[(o.cls == g).values]] = True; print("  ", g, kk.sum(), f(D.s, None, kk), "|no corr", f(D.s, D.y10x.values, kk))
