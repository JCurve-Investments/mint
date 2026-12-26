"""P226 team early: shared parts. Run from /tmp/work/early with the BRIEF's environment."""
import sys, os, json, gzip, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/mint/research/p226")
import numpy as np, pandas as pd, bench as b
from scipy import stats as st
RAW, END, D = b.RAW, b.END, b.D; E_ = f"{RAW}/early"; OLD = "/tmp/work/early/old"; STORE = "/home/user/wt/ll06yn/research/timemachine/data/store"; T = "early"
std = b.standard
def store(name, field, avail=True):
    a = pd.read_csv(f"{STORE}/{name}.csv.gz", usecols=lambda c: c in ("t", "available_at", field)); a = a[(a.t.astype(str) < "2025-07-01") & (a.available_at.astype(str) < "2025-07-01")]; s = pd.Series(pd.to_numeric(a[field], errors="coerce").values, pd.to_datetime((a.available_at if avail else a.t).str[:19])).dropna(); return s[~s.index.duplicated(keep="last")].sort_index()
def btc(): r = b.rets().btc; r.iloc[0] = 0; return (1 + r.fillna(0)).cumprod()
def gold(): r = b.rets().gold; return (1 + r.fillna(0)).cumprod()
def vol(r, hl=20): return ((r ** 2).ewm(halflife=hl, min_periods=20).mean() ** .5)
def ahead(p, h, skip=0): l = np.log(p); return (l.shift(-h - skip) - l.shift(-skip)) / (vol(l.diff()) * h ** .5)
def resid(x, p, y):
    """Clue and result cleaned by ranks of past moves and volatility."""
    l = np.log(p); v = vol(l.diff()); Z = pd.concat([(l - l.shift(k)) / (v * k ** .5) for k in (5, 21, 63)] + [v], axis=1); a = pd.concat([x.reindex(p.index), y, Z], axis=1).replace([np.inf, -np.inf], np.nan).dropna().rank(); a = (a - a.mean()) / a.std(); Q = np.c_[np.ones(len(a)), a.iloc[:, 2:].values]; f = lambda q: q - Q @ np.linalg.lstsq(Q, q, rcond=None)[0]; return pd.Series(f(a.iloc[:, 0].values), a.index), pd.Series(f(a.iloc[:, 1].values), a.index)
def lk(x, y, cut=None, L=91):
    """Link with error and periods."""
    a = pd.concat([x, y], axis=1).replace([np.inf, -np.inf], np.nan).dropna(); r = b.link(a.iloc[:, 0], a.iloc[:, 1], L); cut = pd.Timestamp(cut) if cut else a.index[len(a) // 2]; P = []
    for n, q in ((f"{a.index[0].date()} to {cut.date()}", a[a.index < cut]), (f"{cut.date()} to {a.index[-1].date()}", a[a.index >= cut])):
        if len(q) > 40: z = b.link(q.iloc[:, 0], q.iloc[:, 1], L); P.append(dict(name=n, value=z["link"], se=z["se"]))
    return dict(link=r["link"], se=r["se"], p=r["p"], n=r["n"], periods=P)
def panel(parts, block=91, B=3000, seed=1, names=True):
    """parts {market: (clue, result)}. Ranks inside each market; whole blocks of calendar days over all markets together."""
    O = []; M = {}
    for m, (x, y) in parts.items():
        a = pd.concat([x, y], axis=1).replace([np.inf, -np.inf], np.nan).dropna()
        if len(a) < 60: continue
        q = a.rank(); q = (q - q.mean()) / q.std(); s = q.iloc[:, 0] * q.iloc[:, 1]; M[m] = float(s.mean()); O.append(s)
    s = pd.concat(O); g = s.groupby(((s.index - pd.Timestamp("1970-01-01")).days // block)).agg(["sum", "count"]).values; r = np.random.default_rng(seed).integers(0, len(g), (B, len(g))); z = g[r].sum(1); z = z[:, 0] / z[:, 1]; v = float(s.mean()); e = float(z.std()); t = pd.Series(s.index).sort_values().iloc[len(s) // 2]; h = [float(s[s.index < t].mean()), float(s[s.index >= t].mean())]
    return dict(link=v, se=e, p=float(st.norm.sf(v / e)), n=len(s), markets=len(M), right_sign=sum(k > 0 for k in M.values()), halves=h, mid=str(t.date()), **({"by_market": {k: round(k2, 3) for k, k2 in M.items()}} if names else {}))
def mult(m, asset="btc", start=None, end=None, shift=0):
    """Own multiplier (Series on the date of the PROFIT it changes) for MINT's holding; twin has the same average multiple while held. Late version is one day later."""
    M = b.mint(); m = m.reindex(M.index).fillna(1.); k = "mb" if asset == "btc" else "mg"; h = M["h_" + asset]; s = pd.Timestamp(start) if start else M.index[0]; e = pd.Timestamp(end) if end else M.index[-1]; m = m.where((m.index >= s) & (m.index <= e), 1.); on = (h > 0) & (M.index >= s) & (M.index <= e); c = float(m[on].mean()); tw = pd.Series(1., M.index).where((M.index < s) | (M.index > e), c); n, t = b.multiply(**{k: m}); return n, b.evaluate(n, twin=b.multiply(**{k: tw})[0], x2=b.multiply(**{k: m}, cm=2.)[0], late=b.multiply(**{k: m.shift(1).fillna(1.)})[0], start=s, end=e, turnover=t, extra=dict(average_multiple=c))
def series_of(z, asset, fmt):
    """The account that apply_clue scores (for the combined test)."""
    z = z.dropna(); r = b.rets()[asset].reindex(z.index).fillna(0)
    if fmt == "direction": return b.add_stream(b._direction(z, r, b.COST[asset], b.LAG[asset], 1.)[0])[0]
    m = pd.Series(b.policy(z.values, fmt), z.index).shift(1 + 2 * b.LAG[asset]).reindex(b.mint().index); return b.multiply(**{"mb" if asset == "btc" else "mg": m[m.first_valid_index():m.last_valid_index()].reindex(b.mint().index).fillna(1.)})[0]
KEY = lambda r: {k: r.get(k) for k in ("eq_pp", "se")}
def uses(z, asset, main):
    U = dict(direction="direction", size="position sizing", filter="entry and exit", derisk="loss reduction", boost="winner retention"); return {U[f]: dict(eq_pp=q["eq_pp"], se=q["se"], over_twin_pp=q.get("over_twin", {}).get("gain")) for f in b.FORMATS if f != main for q in [b.apply_clue(z, asset, f)]}
def stream(s, x2=None, late=None, start=None, share=.2, trades=None):
    """Income stream above T-bills; doubled costs and one day late as their own streams."""
    n, w = b.add_stream(s, share); f = lambda q: None if q is None else b.add_stream(q, share)[0]; r = b.evaluate(n, x2=f(x2), late=f(late), start=start, capital=w); a = s[s.index >= n.index[0]]; r["alone"] = dict(per_year_pct=36500 * float(a.mean()), sharpe=b.sharpe(a), sharpe_all_years=b.sharpe(s), first=str(s.index[0].date()), link_with_mint=float(np.corrcoef(a.reindex(n.index).fillna(0), b.mint()["best"].reindex(n.index))[0, 1]))
    if trades is not None: r["poker"] = b.expected_value(trades)
    return n, r
def cal(s): return s.reindex(pd.date_range(s.index[0], min(s.index[-1], END - D))).fillna(0)
def tb(ix):
    """Daily T-bill return for the days between index dates."""
    f = f"{RAW}/t3/dtb3.csv"; a = pd.read_csv(f, index_col=0, parse_dates=True, na_values=".").iloc[:, 0].dropna(); a = a[a.index < END]; return a.reindex(ix, method="ffill").bfill() / 36500 * pd.Series(ix, ix).diff().dt.days.fillna(1)
def need(r, target=1.):
    """Years of history like this one needed to see `target` points (80% chance, one-sided 5%)."""
    if not r or not r.get("se"): return None
    y = r["days"] / 365; return y * (2.487 * r["se"] / target) ** 2
def evid(r):
    o = max(abs(r["eq_pp"]), .1); return f"Error {r['se']:.2f} points a year over {r['days'] / 365:.0f} years. To see +1 point: about {need(r):.0f} years like these; to see its own size ({r['eq_pp']:+.2f}): about {need(r, o):,.0f} years."
Y = lambda s: pd.read_csv(f"{E_}/y_{s}.csv", index_col=0, parse_dates=True)
def b1(s): a = pd.read_csv(f"{RAW}/b1/{s}.csv", index_col=0, parse_dates=True); a = a[~a.index.duplicated(keep="last")]; return a[a.index < END]
FUT = "GCF SIF HGF CLF HOF NGF ZCF ZSF ZWF KCF SBF CTF LEF ZNF ZBF 6EF 6JF 6BF 6AF ESF NQF".split()
def res(n, o=None):
    """Raw numbers kept beside the entries."""
    d = "/tmp/work/early/res"; os.makedirs(d, exist_ok=True); f = f"{d}/{n}.json"
    if o is None: return json.load(open(f))
    json.dump(b.clean(o), open(f, "w"), indent=1); print("##", n, json.dumps(b.clean(o))[:1500], flush=True)
def placebo(z, asset="btc", fmt="size", n=60, seed=5):
    """The same clue moved in time by at least 200 days: what a clue of this shape earns by luck and by its own cost."""
    z = z.dropna(); M = b.mint()["best"]; g = np.random.default_rng(seed); O = []; f = lambda s: (lambda y, x: b.gain(M[y], x[y], B=2)["gain"])(*(lambda x: (x.index[(x.index >= z.index[0]) & (x.index <= z.index[-1] + D)], x))(series_of(s, asset, fmt)))
    v = f(z)
    for k in g.integers(min(200, len(z) // 4), len(z) - min(200, len(z) // 4), n): O.append(f(pd.Series(np.roll(z.values, k), z.index)))
    O = np.array(O); return dict(draws=n, average_pp=float(O.mean()), sd_pp=float(O.std()), own_pp=v, share_as_good=float((O >= v - 1e-9).mean()))
def full(code, z, asset, fmt, h, cut=None, nb=None, px=None, panel_=None, extra=None):
    """Standard record of a clue: money, other uses, placebo, link, neighbours."""
    z = z[(z.index < END)].dropna(); p = px if px is not None else (btc() if asset == "btc" else gold()); y = ahead(p, h, b.LAG[asset]); z0 = z["2015-07-19":]
    o = dict(real=b.apply_clue(z0, asset, fmt), uses=uses(z0, asset, fmt), placebo=placebo(z0, asset, fmt), link=lk(z, y, cut), link_clean=lk(*resid(z, p, y), cut), h=h, halflife_measured=hl(z))
    if nb: o["neighbours"] = {k: b.apply_clue(v[v.index < END].dropna()["2015-07-19":], asset, fmt)["eq_pp"] for k, v in nb.items()}
    if panel_: o["panel"] = panel_
    o |= extra or {}; res(code, o); z0.to_frame("z").to_parquet(f"/tmp/work/early/res/{code}_z.parquet"); series_of(z0, asset, fmt).to_frame("r").to_parquet(f"/tmp/work/early/res/{code}.parquet"); return o
def hl(z):
    """Days until the clue's link with its own past falls to one half."""
    z = z.dropna()
    for k in range(1, 121):
        if z.autocorr(k) < .5: return k
    return 120
def daily(s, lim=5): return s.reindex(pd.date_range(s.index[0], END - D)).ffill(limit=lim)
def fut(m):
    """Closes of a futures market, contract-change jumps clipped later by users."""
    c = b1(m).close; return c[c > 0]
