"""After the exam: does the pipeline see what is planted, is timing right, and the one raw clue that stood out (post hoc, no evidence)."""
from exam3 import *
from data3 import close, rolls
d = load(); R = {}; w = np.flatnonzero(d.yr >= 2013); new, pool = ix(NEW), ix(POOL); g = np.random.default_rng(960005); y = np.nan_to_num(d.y)
R["planted next result, strength .03"] = link(d, (.03 * y + g.standard_normal(y.shape))[np.ix_(w, new)], w, new)["link"]
for m in ("ZF", "CL"):
    c = np.log(close(m)); r = c.diff(); k = rolls(m, c.index); r.iloc[k] = 0; r.iloc[np.minimum(k + 1, len(r) - 1)] = 0; s = r.fillna(0).cumsum().reindex(d.W, method="ffill"); a = (s.shift(-1) - s).iloc[w]; b = pd.Series(d.y[:, ALL.index(m)] * d.V[:, ALL.index(m)], d.W).iloc[w]; R["same result built separately, " + m] = float(a.corr(b))
j = CLUES.index("link"); W = lambda a, b: np.flatnonzero((d.yr >= a) & (d.yr <= b)); f = lambda v, m: [round(link(d, d.X[np.ix_(v, m)][..., j], v, m)[q], 4) for q in ("link", "se")]
R["link clue"] = {f"{n} {a}-{b}": f(W(a, b), m) for n, m in (("pool", pool), ("new", new)) for a, b in ((2005, 2008), (2009, 2012), (2013, 2016), (2017, 2020), (2021, 2025))}; R["link clue, all 41, 2005-25"] = f(W(2005, 2025), np.r_[pool, new]); R["link clue by group, 41, 2013-25"] = {q: f(w, ix([m for m in POOL + NEW if GROUP[m] == q])) for q in dict.fromkeys(GROUP[m] for m in POOL + NEW)}
dl = load("later"); R["link clue, pool 2013-25, one day later"] = [round(link(dl, dl.X[np.ix_(w, pool)][..., j], w, pool)[q], 4) for q in ("link", "se")]; R["link clue points, pool / new 2013-25"] = [row(d, d.X[np.ix_(w, m)][..., j], w, m)["points"] for m in (pool, new)]
save("check", R)
B = ix(["ZN", "ZB", "ZF", "ZT"]); B2 = ix(["ZN", "ZB"]); B3 = ix(["ZF", "ZT"]); Q = {}
for nm, m in (("ZN ZB", B2), ("ZF ZT", B3)):
    for a, b in ((2005, 2012), (2013, 2016), (2017, 2020), (2021, 2025), (2013, 2025)): v = W(a, b); q = row(d, d.X[np.ix_(v, m)][..., j], v, m); Q[f"{nm} {a}-{b}"] = {k: round(q[k], 4) for k in ("link", "se", "points", "points_before_cost")}
save("check_bonds", Q)
