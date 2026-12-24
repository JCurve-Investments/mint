"""REV1-SIZE in its own use (size a trend trade by the score) on 919 new shares, before and after October 2004. RESOLVE-153's code, new markets. Second look: the registered test was the ranking."""
from base import *; from base import _s
from sklearn.linear_model import Ridge
src = open("/home/user/mint/research/resolve153/teams/learn/code/exam3.py").read(); ns = dict(globals()); i = src.index("P0 = pd.read_parquet"); j = src.index("for yr in range(2005, 2026):\n    tr = P0[P0.t1"); j2 = src.index("def third("); j3 = src.index("R = {n: third"); O = {}; Q = {}
for nm in ("us", "land"):
    ns["NEW"] = daily(nm); exec(src[i:j].replace('(N.t0 >= "2005-01-01")', '(N.t0 >= "1987")'), ns); Q[nm] = ns["N"].assign(s=nm); PR, P0 = ns["PR"], ns["P0"]
N = pd.concat(Q.values(), ignore_index=True); N["rk"] = np.nan
def score(tr, k): X = tr[PR].astype(float); mu, s = X.mean().fillna(0), X.std().fillna(1) + 1e-9; Z = lambda q: ((q[PR].astype(float) - mu) / s).clip(-3, 3).fillna(0).values; mod = Ridge(300.).fit(Z(tr), np.clip(tr.y, -4, 4)); N.loc[k, "rk"] = np.searchsorted(np.sort(mod.predict(Z(tr))), mod.predict(Z(N[k]))) / len(tr)
for yr in range(2005, 2026): score(P0[P0.t1 < pd.Timestamp(f"{yr}-01-01")], (N.t0.dt.year == yr).values)
score(P0[P0.t0 >= "2005-01-01"], (N.t0 < "2004-10-01").values); N = N[N.rk.notna()]; exec(src[j2:j3], ns); third = ns["third"]
for n, k in (("2005 on", N.t0 >= "2005"), ("before October 2004", N.t0 < "2004-10-01"), ("us 2005 on", (N.t0 >= "2005") & (N.s == "us")), ("land 2005 on", (N.t0 >= "2005") & (N.s == "land"))): r = O[n] = third(N[k].assign(gross=N[k].gross), 1); print(n, {a: round(r[a], 4) for a in ("best_minus_worst", "se", "p", "best", "worst")}, r["trades"], sh(r["sized_minus_equal"]))
save("revsize", O)
def dl(v):
    e, s2 = np.array([x[0] for x in v]), np.array([x[1] ** 2 for x in v]); w = 1 / s2; m = (w * e).sum() / w.sum(); Q = (w * (e - m) ** 2).sum(); t2 = max(0, (Q - len(e) + 1) / (w.sum() - (w ** 2).sum() / w.sum())); w = 1 / (s2 + t2); return (w * e).sum() / w.sum(), w.sum() ** -.5, t2 ** .5
S = json.load(open(f"{W_}/out/settle.json")); S["diff"]["REV1-SIZE as size"] = dict(parts=[[.24, .10], [O["2005 on"]["sized_minus_equal"]["gain"], O["2005 on"]["sized_minus_equal"]["se"]], [-.148, .077], [O["before October 2004"]["sized_minus_equal"]["gain"], O["before October 2004"]["sized_minus_equal"]["se"]], [-.31, .21], [.31, .51]]); S["diff"]["HYB1 without coins"] = dict(parts=[p for i, p in enumerate(S["diff"]["HYB1-REGIME"]["parts"]) if i != 1]); R = {}
print("\nwith a true spread between sets of markets allowed (random effects)")
for g, pr, tiny in (("diff", ST.PRIOR, .10), ("book", ST.PRIOR_SR, .163)):
    for c, d in S[g].items(): m, e, t = dl(d["parts"]); R[f"{g} {c}"] = dict(est=m, se=e, tau=t, hi=m + 1.645 * e, chance=ST.shrink(m, e, pr)[2], five={y: round(ST.settle(m, e, y, 5, prior=pr, tiny=tiny)["settled"], 2) for y in (5, 7, 10, 20, 30)}); q = R[f"{g} {c}"]; print(f"{g} {c:52s} {m:+.2f} ({e:.2f}) tau {t:.2f} hi {q['hi']:+.2f} chance {q['chance']:.2f} settle in 5y if years behind = {q['five']}")
save("random_effects", R)
