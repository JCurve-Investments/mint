"""POKER-TRUE in its own use (size by the clue, against one size) on the 218 new contracts: the frozen rule of RESOLVE-153's reserve test, unchanged."""
from base import *
x = pd.read_parquet(f"{F1}/um_new.parquet"); x = x[x.date < END]; P = {}
for s, g in x.groupby("s"): g = g.set_index("date").sort_index().asfreq("D"); r = g.c.pct_change(fill_method=None).clip(-.9, 1.5); z = lambda v, n=90: ((v - v.shift(1).rolling(n, min_periods=60).mean()) / v.shift(1).rolling(n, min_periods=60).std()).clip(-3, 3); l = np.log(g.c); P[s] = pd.DataFrame(dict(r=r, z=-z(np.log((g.tb / (g.v - g.tb)).where((g.tb > 0) & (g.v > g.tb)))), hi=l > l.shift(1).rolling(10).max(), sd=np.sqrt((l.diff() ** 2).ewm(halflife=20, min_periods=20).mean())))
def bookof(q, w, cm, c): on = q.hi.rolling(5, min_periods=1).max(); w = w.where(q.hi).ffill(limit=4); h = ((.1 / 365 ** .5 / q.sd).clip(upper=1.5) * w * on).where(q.z.notna(), 0).shift(1).fillna(0); return (h * q.r.fillna(0) - h.diff().abs().fillna(0) * c * cm)[q.z.notna().shift(1, fill_value=False)]
O = {}
for n, cm, c in ((".15% a side as before", 1., .0015), (".05% a side", 1., .0005), ("doubled", 2., .0015)): a, o = (pd.concat([bookof(q, (1 + q.z * k).clip(0, 2).fillna(1), cm, c).rename(s) for s, q in P.items()], axis=1).mean(axis=1) for k in (1, 0)); k = a.notna() & o.notna(); O[n] = compare(a[k].values, o[k].values, ann=365., L=91); print(n, sh(O[n]))
save("poker2", O)
