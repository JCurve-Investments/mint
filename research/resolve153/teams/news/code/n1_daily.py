"""Is the AI vote's link a forecast or an era effect? And the daily book (T1), gate (T2), extreme (T3)."""
from trades import *; sys.path.insert(0, "/home/user/mint/research/resolve153"); import res, pickle
r = pd.read_parquet(f"{RAW}/r153_news/ev_ai.parquet"); q = r[r.ai.notna() & r.d1.notna()].sort_values("i").reset_index(drop=True); q["y"] = (q.d1 / q.sigma).clip(-4, 4); q["bl"] = q.i // 7200; q["w"] = np.where(q.alert0, 1., (len(r) - r.alert0.sum()) / (~q.alert0).sum())
def L(x, y, m=None):
    d = pd.DataFrame(dict(x=x, y=y, w=q.w, b=q.bl)).dropna(); d = d if m is None else d[m[d.index]]; w = d.w; a = d.x - np.average(d.x, weights=w); c = d.y - np.average(d.y, weights=w); z = a * c / np.average(a * a, weights=w) ** .5 / np.average(c * c, weights=w) ** .5; v = np.average(z, weights=w); g = (w * (z - v)).groupby(d.b).sum(); return round(float(v), 3), round(float((g ** 2).sum() ** .5 / w.sum()), 3), len(d)
def dm(c, k): g = q.groupby(k); return q[c] - g[c].transform("mean")
Qr = q.made.dt.to_period("Q"); Mo = q.made.dt.to_period("M"); O = {}
O["plain"] = L(q.ai, q.y); O["within quarter (side minus the quarter's usual lean; result minus quarter's mean)"] = L(dm("ai", Qr), dm("y", Qr)); O["within month"] = L(dm("ai", Mo), dm("y", Mo)); O["within event type"] = L(q.ai - q.groupby("f").ai.transform("mean"), q.y)
wk = {}
p, lo = minutes(); at = lambda i: np.where(i < len(p), p[np.minimum(i, len(p) - 1)], np.nan)
for nm, a, z in (("6 to 24 h", 360, 1440), ("day 2", 1440, 2880), ("day 3 to 5", 2880, 7200), ("day 6 to 30", 7200, 43200), ("first hour", 1, 60), ("hours 2 to 6", 60, 360)): wk[nm] = L(q.ai, pd.Series(100 * (at(q.i.values + z) / at(q.i.values + a) - 1) / q.sigma.values / ((z - a) / 1440) ** .5).clip(-4, 4))
O["by delay"] = wk
O["many outlets (known stories)"] = L(q.ai, q.y, (q.n_24h >= 3)); O["one outlet"] = L(q.ai, q.y, (q.n_24h == 1))
for y in range(2020, 2026): O[str(y)] = L(q.ai, q.y, q.made.dt.year == y)
# daily clue, own past lean removed, next day
def daily(c, m=None):
    z = q if m is None else q[m]; s = (z[c] * z.w).groupby(z.made.dt.floor("D")).sum() / z.w.groupby(z.made.dt.floor("D")).sum(); n = s.shift(1).rolling(120, min_periods=30); return ((s - n.mean()) / n.std().clip(lower=.2)).clip(-3, 3).dropna()
R_ = b.rets().btc; v = (R_ ** 2).ewm(halflife=20, min_periods=20).mean() ** .5; y1 = (R_.shift(-1) / v); SER = {}
for nm, c, m in (("AI alone", "ai", None), ("AI + veto", "side", None), ("AI + veto, alerts only", "side", q.alert0), ("keyword", "kw", None)):
    z = daily(c, m); k = b.link(z.values, y1.reindex(z.index).values, L=20); ix = pd.date_range(z.index[0], "2025-02-06"); zz = z.reindex(ix).fillna(0); rr = R_.reindex(ix).fillna(0); vv = v.reindex(ix); h = (zz.clip(-2.5, 2.5) * .10 / 365 ** .5 / vv).clip(-1.5, 1.5).fillna(0)
    def bk(late, cm, h=h, rr=rr): w = h.shift(1 + late).fillna(0); return w * rr - w.diff().abs().fillna(0) * COST * cm
    J = res.judge(bk(0, 0.), bk(0, 1.), bk(0, 2.), late=bk(1, 1.)); SER[nm] = J.pop("account"); O["daily " + nm] = dict(link=[k["link"], k["se"], k["n"]], gain=J["eq_pp"], se=J["se"], lo=J["lo"], hi=J["hi"], x2=J["x2cost_pp"], gross=J["gross_pp"], late=J["late_pp"], own=J["own"]); O["_" + nm] = J
    if nm in ("AI alone", "AI + veto"):
        g = res.gate(bk(0, 1.), 2., 2); x = bk(0, 1.) * g; O["T2 " + nm] = float(g.mean()); mu = res.extreme(zz, n=400, mp=90); a, t = b.multiply(mb=mu.shift(1)); e = b.evaluate(a[ix[0]:ix[-1]], x2=b.multiply(mb=mu.shift(1), cm=2.)[0]); O["T3 " + nm] = [e["eq_pp"], e["se"], e["lo"], e["hi"], e["x2cost_pp"]]; SER["T3 " + nm] = a[ix[0]:ix[-1]]
for k, x in O.items():
    if k[0] != "_": print(k, x if not isinstance(x, dict) else json.dumps(b.clean(x)))
pickle.dump((O, SER), open("/tmp/work/news/n1_daily.pkl", "wb"))
