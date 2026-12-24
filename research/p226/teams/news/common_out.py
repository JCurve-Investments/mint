"""Saves one entry's measured results outside the repository; finalize.py turns them into entry files with their texts."""
import pickle, os
from nw import *
R_ = "/tmp/work/news/res"; os.makedirs(R_, exist_ok=True)
def keep(code, **k):
    f = f"{R_}/{code}.pkl"; o = pickle.load(open(f, "rb")) if os.path.exists(f) else {}; o.update(k); pickle.dump(o, open(f, "wb")); r = k.get("real"); fc = k.get("forecast")
    if r: print(f"{code:16s} gain {r['eq_pp']:+.2f} ({r['se']:.2f}) [{r['lo']:+.1f},{r['hi']:+.1f}] raw {r['raw_pp']:+.2f} x2 {r.get('x2cost_pp')} late {r.get('late_pp')} twin {r.get('over_twin',{}).get('gain')} noby {r.get('without_best_year_pp')} {r['window']} {r['by_year']}", flush=True)
    if fc: print(f"   fc link {fc.get('link')} se {fc.get('se')} p {fc.get('p')} n {fc.get('n')} {fc.get('periods')}", flush=True)
def fc(x, y, split=None, names=("old years", "2024 on"), L=b.BLOCK):
    """Rank link by day, whole and in two parts."""
    d = pd.DataFrame(dict(x=x, y=y)).replace([np.inf, -np.inf], np.nan).dropna(); a = b.link(d.x.values, d.y.values, L=L); s = pd.Timestamp(split) if split else d.index[len(d) // 2]; nm = names if split else (f"before {str(s)[:10]}", f"from {str(s)[:10]}"); P_ = []
    for n, q in zip(nm, (d[d.index < s], d[d.index >= s])):
        if len(q) > 40 and q.x.std() > 0: k = b.link(q.x.values, q.y.values, L=L); P_.append(dict(name=n, value=k["link"], se=k["se"], n=k["n"]))
    return dict(link=a["link"], se=a["se"], p=a["p"], n=a["n"], lo=a["lo"], hi=a["hi"], periods=P_)
def stream(s, s2=None, late=None, twin=None, ev=None, share=.2):
    """Income stream at a fifth of MINT's risk, with doubled costs, one day late, and a clue-free twin."""
    z = s.index[-1]; A = lambda x: b.add_stream(x)[0][:z]; n, w = b.add_stream(s); n = n[:z]; k = dict(capital=w)          # add_stream pads with zeros to June 2025: cut at the end of the data
    if s2 is not None: k["x2"] = A(s2)
    if late is not None: k["late"] = A(late)
    if twin is not None: k["twin"] = A(twin)
    e = b.evaluate(n, **k); e["alone_sharpe"] = b.sharpe(s); e["alone_pct_a_year"] = 36500 * float(s.mean())
    if ev is not None: e["poker"] = b.expected_value(ev)
    return n, e
def series_of(z, asset, fmt):
    """The account behind apply_clue, for the combined test."""
    z = z.dropna(); r = b.rets()[asset].reindex(z.index).fillna(0)
    if fmt == "direction": return b.add_stream(b._direction(z, r, b.COST[asset], b.LAG[asset], 1.)[0])[0][:z.index[-1]]
    m = pd.Series(b.policy(z.values, fmt), z.index); return b.multiply(**{"mb" if asset == "btc" else "mg": m.shift(1 + 2 * b.LAG[asset])})[0][z.index[0]:z.index[-1] + D]
def apply(z, asset, fmt):
    """apply_clue, with the direction format cut at the clue's last day (the bench pads it with zeros to June 2025)."""
    if fmt != "direction": return b.apply_clue(z, asset, fmt)
    z = z.dropna(); r = b.rets()[asset].reindex(z.index).fillna(0); f = lambda l, c: b._direction(z, r, b.COST[asset], l + b.LAG[asset], c); s, t = f(0, 1.); n, e = stream(s, f(0, 2.)[0], f(1, 1.)[0]); e["turnover_per_year"] = t * e["capital_share"]; return e
def clue(code, z, asset, fmt, y=None, split=None, uses=True, lab=None, **k):
    r = apply(z, asset, fmt); u = {}
    if uses:
        for f in b.FORMATS:
            if f != fmt: q = apply(z, asset, f); u[f] = dict(eq_pp=q["eq_pp"], se=q["se"], over_twin=q.get("over_twin", {}).get("gain"), secondary=True)
    y = nxt(asset) if y is None else y; F = fc(z, y.reindex(z.index), split); keep(code, series=series_of(z, asset, fmt), real=r, uses=u, forecast=F, lab=b.lab_clue(fmt, asset, link_measured=F["link"], **(lab or {})), **k); return r
def nxt(asset="btc", h=1, scale=True):
    """Return of the next h days after each date (gold: one session later), divided by past volatility."""
    r = b.rets()[asset]; l = np.log1p(r.fillna(0)); v = (r ** 2).ewm(halflife=20, min_periods=20).mean() ** .5; g = b.LAG[asset]; f = sum(l.shift(-j - g) for j in range(1, h + 1)); return f / (v * h ** .5) if scale else f
