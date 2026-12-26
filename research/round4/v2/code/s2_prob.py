"""Rough chance of a forced closing. ASSUMPTIONS: a day's largest rise is drawn from ten other coins (hourly closes 2019 to June 2025), each divided by its own daily volatility and multiplied by Bitcoin's volatility on the day of the state; the state is one of my ledger's past days; money cannot be sent in time; days are drawn independently. Not a forecast."""
import sys, json; sys.path.insert(0, "/home/user/mint/research/round4/v2/code"); from s2_static import *
C = pd.read_parquet(f"{RAW}/trend/coins_1h.parquet"); D = C.resample("D").last().pct_change(fill_method=None); v = ((D ** 2).ewm(halflife=20, min_periods=20).mean() ** .5).shift(1); G1 = dict(sellfund=1, rcap=1.6, Clo=.20); O = {}
for nm, k in (("version 2", {}), ("repaired", G1)):
    u = frame(M, run(M, par(**k))[2]).iloc[1:]["2015-10-01":]; u = u[u.index.hour == 0]; c, d, q = (u.cx1 + u.cx2) / u.E, (u.d1 + u.d2) / u.E, u.Qnet / u.E; P = pd.Series(M["P"], M["ix"])[::24]; bv = ((P.pct_change() ** 2).ewm(halflife=20, min_periods=20).mean() ** .5).reindex(u.index)
    def F(c, d, q, hc=.95, mm=.01, z=0.): a = d + hc * c - mm * q.abs(); s = q + hc * c - mm * q.abs(); return ((1 + np.where(s < 0, -a / np.minimum(s, -1e-12), np.inf)) / (1 + z) - 1) / bv.values
    B = {"both exchanges working": F(c, d, q), "coins valued 80%, mark 5% above": F(c, d, q, .8, z=.05), "one exchange carries everything": F(c / 2, d / 2, q)}
    for h, n in (("24 hours", 24), ("7 days", 168)):
        x = (C.rolling(n).max().shift(-n) / C - 1); x = x[x.index.hour == 0].div(v).stack().values; x = np.sort(x[np.isfinite(x)])
        for b, y in B.items(): O.setdefault(f"{b}, rise within {h}", {})[nm] = f"{100 * float((1 - np.searchsorted(x, y) / len(x)).mean()):.4f}% of days"
print(json.dumps(O, indent=1)); json.dump(O, open("/home/user/mint/research/round4/v2/out/s2_prob.json", "w"), indent=1)
f = lambda dol, lg: -(dol - .01 * lg) / (lg * .99); print("option E (pair off, .425 long on dollars): fall that closes", {f"dollars {a}": round(100 * f(a, .425), 1) for a in (.24, .19, .12, .095)}); P = pd.Series(M["P"], M["ix"]); L = pd.Series(M["Lo"], M["ix"]); print({n: round(100 * float((L.rolling(n).min().shift(-n) / P - 1).min()), 1) for n in (1, 24, 72)})
