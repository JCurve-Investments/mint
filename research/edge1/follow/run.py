import sys, os, json
sys.path.insert(0, "/home/user/wt/e8/research/clones_v2")
from v2 import *
H = os.path.dirname(os.path.abspath(__file__))
def old(s): r = json.load(open(f"{RAW}/v2/old_{s}.json"))["chart"]["result"][0]; x = pd.Series(r["indicators"]["quote"][0]["close"], pd.to_datetime(r["timestamp"], unit="s").normalize()).dropna(); return x[~x.index.duplicated()]
def yjs(s):
    import urllib.request; f = f"/tmp/e8/raw/e1/f_{s}.json"
    if not os.path.exists(f): open(f, "wb").write(urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?interval=1d&period1=1100000000&period2=1751241600&events=div", headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read())
    r = json.load(open(f))["chart"]["result"][0]; x = pd.Series(r["indicators"]["adjclose"][0]["adjclose"], pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(r["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize()).dropna(); return x[x.index < "2025-06-30"]
def one(sp, b, k=21, late=1):
    d = pd.DataFrame(dict(s=np.log(sp).diff(), b=b)).dropna(); vs, vb = (d[c].rolling(250).std() for c in "sb"); x = -(d.s.rolling(k).sum() / (vs * k ** .5)).clip(-3, 3); c = d.b.cumsum(); y = (c.shift(-5 - late) - c.shift(-late)) / (vb * 5 ** .5); T = pd.DataFrame(dict(x=x, y=y, t1=d.b.rolling(21).sum() / (vb * 21 ** .5), t3=d.b.rolling(63).sum() / (vb * 63 ** .5), vb=vb)).dropna().iloc[::5]; return T
def stats(T):
    X = np.c_[np.ones(len(T)), T.t1, T.t3]; r = lambda v: v - X @ np.linalg.lstsq(X, v, rcond=None)[0]; a, y = r(T.x.values), r(np.clip(T.y.values, -4, 4)); q = pd.Series(a / a.std() * y / y.std(), T.index); t = test(q, 50.4); w = T.x * (.1 / 50.4 ** .5) / (T.vb * 5 ** .5); p = w * T.y * T.vb * 5 ** .5; net = p - .0004 * w.diff().abs().fillna(w.abs()); return dict(link=t["mean"], se=t["se"], p=t["p"], halves=t["halves"], n=len(T), points_a_year=5040 * net.mean() * .1 / (net.std() * 50.4 ** .5), before_costs=5040 * p.mean() * .1 / (p.std() * 50.4 ** .5))
O = {}; sp, tn = old("GSPC"), old("TNX"); tn = tn[tn > 0]; b = (-8 * tn.diff() / 100).clip(-.05, .05); T = one(sp, b); T = T[:"2001-12-31"]; O["F1"] = stats(T); O["F1 decades"] = {str(y): stats(T[f"{y}":f"{y+9}"]) for y in (1970, 1980, 1990)}; O["F1 others"] = {f"look-back {k}": stats(one(sp, b, k)[:"2001-12-31"]) for k in (10, 42, 63)} | {"one more day late": stats(one(sp, b, 21, 2)[:"2001-12-31"])}
S = yjs("SPY"); dx = np.log(yh("DX-Y.NYB").close).diff(); P = {}
for f in ("IGOV", "BWX", "ISHG", "WIP"): c = np.log(yjs(f)).diff(); z = pd.DataFrame(dict(c=c, d=dx.reindex(c.index).fillna(0))).dropna(); be = z.c.rolling(250, min_periods=60).cov(z.d) / z.d.rolling(250, min_periods=60).var(); P[f] = one(S, z.c - be.shift(1) * z.d)
O["F2 each"] = {f: stats(T) for f, T in P.items()}; q = []
for f, T in P.items(): X = np.c_[np.ones(len(T)), T.t1, T.t3]; r = lambda v: v - X @ np.linalg.lstsq(X, v, rcond=None)[0]; a, y = r(T.x.values), r(np.clip(T.y.values, -4, 4)); q.append(pd.Series(a / a.std() * y / y.std(), T.index.to_period("W").start_time))
O["F2"] = test(pd.concat(q, axis=1).mean(axis=1).dropna().sort_index(), 50.4); json.dump(O, open(f"{H}/out/follow.json", "w"), indent=1, default=float)
for k, v in O.items(): print(k, json.dumps(v, default=lambda x: round(float(x), 4))[:900])
