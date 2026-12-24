"""Spread of the true effect between single markets for the two replacement rules (jackknife errors per market, blocks of 91 days). Also gold's sister metals."""
from common import *
import pickle
Z = {}; 
for part in ("open", "reserve"):
    z, _ = pickle.load(open(f"/tmp/work/quant/timing_{part}.pkl", "rb"))
    for c in ("GOLD-CALM", "GOLD-MOM12"):
        for cl, M in z.get((c, 1, "all"), {}).items(): Z.setdefault(c, {}).setdefault(cl, {}).update(M)
o = {}
for c, K in Z.items():
    L = []
    for cl, M in K.items():
        ppy = 365 if cl == "coins" else 252
        for m, s in M.items():
            a = np.asarray(s, float)
            if a[:, 0].sum() < 1500: continue
            f = lambda S_: ((lambda n, x, xx, y, yy: (x / n / np.sqrt(np.maximum(xx / n - (x / n) ** 2, 1e-18)) - y / n / np.sqrt(np.maximum(yy / n - (y / n) ** 2, 1e-18))) * ppy ** .5)(*S_)); t = a.sum(0); v = float(f(t)); jk = f((t - a).T); n = len(a); e = float(np.sqrt((n - 1) / n * ((jk - jk.mean()) ** 2).sum()))
            if e > 0 and np.isfinite(e) and abs(v) < 5: L.append((cl, m, v, e))
    d = pd.DataFrame(L, columns=["cl", "m", "v", "e"]); w = 1 / d.e ** 2; mu = (w * d.v).sum() / w.sum(); q = (w * (d.v - mu) ** 2).sum(); t2 = max(0, (q - len(d) + 1) / (w.sum() - (w ** 2).sum() / w.sum())); o[c] = dict(markets=len(d), mean=float(mu), tau=float(t2 ** .5), q=float(q)); print(c, o[c], {k: (len(g), round(float(np.average(g.v, weights=1 / g.e ** 2)), 3)) for k, g in d.groupby("cl")}); print(d[d.m.str.contains("SI=F|PL=F|PA=F|GC|XA|HG")].round(2).to_string())
dump("tau_rule", o)
