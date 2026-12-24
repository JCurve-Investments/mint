"""Shared parts of the volatility and options team. A row dated d holds what is known at the END of day d; targets lie after d. Nothing dated 2025-07-01 or later is used."""
import glob, json, os, sys, warnings, zipfile; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy import stats as st
import bench as b
RAW, END, D = b.RAW, b.END, b.D; VR = f"{RAW}/volopt"; TEAM = "volopt"; STORE = "/home/user/wt/ll06yn/research/timemachine/data/store"; OUT = f"{VR}/out"; os.makedirs(OUT, exist_ok=True)
LAM = .5 ** (1 / 20)
# ------------------------------------------------------------------ data
def hourly(A):
    f = f"{VR}/h_{A}.pkl"
    if os.path.exists(f): return pd.read_pickle(f)
    L = []
    for g in sorted(glob.glob(f"{RAW}/spot/*.zip" if A == "BTC" else f"{RAW}/coins/{A}/*.zip")): z = zipfile.ZipFile(g); a = pd.read_csv(z.open(z.namelist()[0]), header=None, dtype=str, usecols=[0, 2, 3, 4, 7]); L.append(a[a[0].str.isdigit()].astype(float))
    a = pd.concat(L); t = np.where(a[0] > 1e14, a[0] / 1000, a[0]); s = pd.DataFrame(dict(c=a[4].values, qv=a[7].values, hi=a[2].values, lo=a[3].values), pd.to_datetime(t, unit="ms") + pd.Timedelta(hours=1))
    if A == "BTC": c = json.load(open(f"{RAW}/cb.json")); c = pd.DataFrame(dict(c=[x[4] for x in c], qv=[x[4] * x[5] for x in c], hi=[x[2] for x in c], lo=[x[1] for x in c]), pd.to_datetime([x[0] for x in c], unit="s") + pd.Timedelta(hours=1)); s = pd.concat([c[c.index < s.index[0]], s])
    s = s[~s.index.duplicated()].sort_index(); s = s[s.index <= END].asfreq("h"); s["c"] = s.c.ffill(); s.to_pickle(f); return s
def coin(A):
    """Per UTC day: r, v (hourly squares), c close, qv dollars traded."""
    h = hourly(A); r = np.log(h.c).diff(); k = (h.index - pd.Timedelta(hours=1)).normalize(); g = r.groupby(k); d = pd.DataFrame(dict(r=g.sum(), v=(r ** 2).groupby(k).sum(), c=h.c.groupby(k).last(), qv=h.qv.groupby(k).sum(), hi=h.hi.groupby(k).max(), lo=h.lo.groupby(k).min())); return d[(d.index < END) & (d.v > 1e-8)]
_Y = None
def yahoo():
    global _Y
    if _Y is None: _Y = pd.read_parquet(f"{RAW}/tech1/yahoo.parquet"); assert _Y.date.max() < END
    return _Y
def names(kinds=("other", "gold", "gold_like", "bench")): y = yahoo(); return sorted(y[y.kind.isin(kinds)].m.unique())
def mkt(m):
    x = yahoo(); x = x[x.m == m].set_index("date").sort_index(); x = x[~x.index.duplicated()]; x = x[(x[["o", "h", "l", "c", "adj"]] > 0).all(axis=1)]; k = x.adj / x.c; r = np.log(x.adj).diff().clip(-.4, .4); on = np.log(x.o * k / x.adj.shift(1)).clip(-.4, .4); d = pd.DataFrame(dict(r=r, v=on ** 2 + np.log(x.h / x.l) ** 2 / (4 * np.log(2)), c=x.adj)).dropna(); fl = d.r.rolling(250, min_periods=60).var().bfill() * .01; d["v"] = np.maximum(d.v, np.maximum(fl, 1e-8)); return d
def gold(): return mkt("GLD")
IV = {"GLD": "GVZCLS", "USO": "OVXCLS", "SLV": "VXSLVCLS", "FXE": "EVZCLS", "EEM": "VXEEMCLS", "EWZ": "VXEWZCLS", "FXI": "VXFXICLS", "GDX": "VXGDXCLS", "XLE": "VXXLECLS", "QQQ": "VXNCLS", "IWM": "RVXCLS", "DIA": "VXDCLS", "AAPL": "VXAPLCLS", "AMZN": "VXAZNCLS", "GOOGL": "VXGOGCLS", "GS": "VXGSCLS", "IBM": "VXIBMCLS", "SPY": "VIXCLS"}
def implied(m): s = pd.read_csv(f"{VR}/iv/{IV[m]}.csv", index_col=0, parse_dates=True).iloc[:, 0]; s = pd.to_numeric(s, errors="coerce").dropna(); return s[s.index < END] / 100
def anymkt(m):
    """tech1, or a Yahoo JSON file of the other folders for the funds tech1 lacks."""
    if (yahoo().m == m).any(): return mkt(m)
    for p in ("volopt", "v2", "k5"):
        f = f"{RAW}/{p}/y_{m}.json"
        if os.path.exists(f): return yj(f)
    raise KeyError(m)
def yj(f):
    r = json.load(open(f))["chart"]["result"][0]; q = r["indicators"]["quote"][0]; ix = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(r["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize(); a = pd.DataFrame(dict(o=q["open"], h=q["high"], l=q["low"], c=q["close"], adj=r["indicators"]["adjclose"][0]["adjclose"]), ix).dropna(); a = a[~a.index.duplicated()]; assert a.index.max() < END
    k = a.adj / a.c; on = np.log(a.o * k / a.adj.shift(1)); d = pd.DataFrame(dict(r=np.log(a.adj).diff(), v=on ** 2 + np.log(a.h / a.l) ** 2 / (4 * np.log(2)), c=a.adj, o=a.o * k)).dropna(); d["v"] = d.v.clip(lower=1e-8); return d
def store(n, col=None): x = pd.read_csv(f"{STORE}/{n}.csv.gz"); x = x[x.t < "2025-07-01"]; x["t"] = pd.to_datetime(x.t).dt.tz_localize(None); x["available_at"] = pd.to_datetime(x.available_at).dt.tz_localize(None); return x
def releases():
    """UTC time and type of every CPI, jobs and Fed release to June 2025."""
    return pd.concat([pd.DataFrame(dict(t=store(f"e_{n}_release").t, k=n)) for n in ("cpi", "nfp", "fomc")]).sort_values("t").reset_index(drop=True)
# ------------------------------------------------------------------ forecasts
def base_x(d): return pd.DataFrame(dict(h1=np.log(d.v), h5=np.log(d.v.rolling(5).mean()), h22=np.log(d.v.rolling(22).mean())), d.index)
def target(d, h=1): return d.v.rolling(h).mean().shift(-h)
def wf(X, y, h=1, first=500, step=21, mask=None):
    """Walk-forward line on log(y); refit every `step` rows on rows whose target is already known; level corrected on the same past. mask: rows used for fitting."""
    n = len(y); Z = np.c_[np.ones(n), np.asarray(X, float)]; Y = np.log(np.asarray(y, float)); ok = np.isfinite(Z).all(1); g = ok & np.isfinite(Y) & (True if mask is None else np.asarray(mask)); f = np.full(n, np.nan); cnt = np.cumsum(g); s = int(np.searchsorted(cnt, first)) + h
    for a in range(s, n, step):
        tr = np.flatnonzero(g[:a - h + 1]); B = np.linalg.lstsq(Z[tr], Y[tr], rcond=None)[0]; e = np.exp(Z[tr] @ B); k = np.exp(Y[tr]).sum() / e.sum(); te = np.arange(a, min(a + step, n)); te = te[ok[te]]; f[te] = k * np.exp(Z[te] @ B)
    return pd.Series(f, y.index)
def ewma(d): return (d.r ** 2).ewm(alpha=1 - LAM, min_periods=30, adjust=False).mean()
def level(f, y, h=1, n=250, m=60): return f * (y / f).shift(h).rolling(n, min_periods=m).mean()
def ql(y, f): q = y / f; return q - np.log(q) - 1
def mean_se(x, L=60, B=2000):
    x = np.asarray(pd.Series(x).dropna(), float)
    if len(x) < 10: return dict(gain=np.nan, se=np.nan, p=np.nan, n=len(x))
    s = b._sums([x], min(L, max(2, len(x) // 6)), B, 1)[0]; m, e = float(x.mean()), float(s.std()); return dict(gain=m, se=e, p=float(st.norm.sf(m / e)) if e > 0 else 1., n=len(x))
def cmpf(y, f0, f1, cuts=("2016-01-01", "2020-01-01"), L=60):
    """Forecast record: loss of f0 minus loss of f1."""
    x = (ql(y, f0) - ql(y, f1)).dropna(); r = mean_se(x, L); r["loss_base"] = float(ql(y, f0).reindex(x.index).mean()); c = [pd.Timestamp("1900"), *map(pd.Timestamp, cuts), pd.Timestamp("2100")]; r["periods"] = []
    for a, z in zip(c[:-1], c[1:]):
        q = x[(x.index >= a) & (x.index < z)]
        if len(q) > 60: m = mean_se(q, L); r["periods"].append(dict(name=f"{q.index[0].year}-{q.index[-1].year}", value=m["gain"], se=m["se"]))
    return r, x
def pool(L):
    """Average of per-day loss gains of several markets on a common calendar (error by blocks of time, so shared days are not counted twice)."""
    X = pd.DataFrame(L).sort_index().clip(-3, 3); m = X.mean(axis=1).dropna(); r = mean_se(m, 60); r["markets"] = X.shape[1]; r["better"] = int((X.mean() > 0).sum()); return r, m
def fdict(r, others=None, link=None): o = dict(link=link, loss_improvement=r["gain"], se=r["se"], p=r["p"], n=r["n"], periods=r.get("periods", [])); return o | (dict(other_markets=others) if others else {})
# ------------------------------------------------------------------ money
_S = None
def book(m, k):
    """Gold: value known at the close of session i -> dated by the day on which the profit of session i + k is booked (one day after it). k = 2: next close fills it, the session after earns."""
    global _S
    if _S is None: _S = gold().index
    q = m.dropna(); q = q.groupby(_S[np.clip(np.searchsorted(_S, q.index, side="left"), 0, len(_S) - 1)]).last(); i = np.searchsorted(_S, q.index) + k; ok = i < len(_S); return pd.Series(q.values[ok], _S[i[ok]] + D)
def account(mb=None, mg=None, lb=1, lg=2, cm=1.):
    """MINT with changed holdings. mb, mg are dated by the day whose end makes them known; lb = days, lg = gold sessions until the first profit they change."""
    return b.multiply(None if mb is None else mb.shift(lb, freq="D"), None if mg is None else book(mg, lg), cm)
def money(mb=None, mg=None, lb=1, lg=2, start=None, extra=None):
    M = b.mint(); n, t = account(mb, mg, lb, lg); s = pd.Timestamp(start) if start is not None else max(b.START, max(x.dropna().index[0] for x in (mb, mg) if x is not None)); tw = {}
    for k, m in (("mb", mb), ("mg", mg)):
        if m is None: continue
        q = (m.shift(lb, freq="D") if k == "mb" else book(m, lg)).reindex(M.index).ffill().fillna(1.); h = M["h_btc" if k == "mb" else "h_gold"]; on = (h > 0) & (M.index >= s); tw[k] = float((q * h)[on].sum() / h[on].sum())
    T = b.multiply(**{k: pd.Series(v, M.index) for k, v in tw.items()})[0]; r = b.evaluate(n, twin=T, x2=account(mb, mg, lb, lg, 2.)[0], late=account(mb, mg, lb + 1, lg + 1)[0], start=s, turnover=t, capital=0., extra=dict(average_multiple=tw) | (extra or {})); return r, n[s:]
def mult(f0, f1, lo=0., hi=2.): return np.sqrt(f0 / f1).clip(lo, hi).dropna()
def add(s, ref=None, share=.2, cap=2.):
    """bench.add_stream, but the size comes from the risk of `ref`, the same book held all the time. (add_stream sizes a mostly idle book on its idle days: it then jumps to the cap, and days with no activity are dropped.)"""
    if ref is None: return b.add_stream(s, share)
    B_ = b.mint()["best"]; a = max(s.index[0], ref.index[0]); B_ = B_[B_.index >= a]; s, ref = s.reindex(B_.index).fillna(0), ref.reindex(B_.index).fillna(0); w = (share * B_.rolling(365, min_periods=60).std().shift(2) / ref.rolling(180, min_periods=60).std().shift(2)).clip(upper=cap); k = w.notna(); return (B_[k] + w[k] * s[k]), float((w[k] * (s[k] != 0)).mean())
def stream(s, s2=None, late=None, share=.2, ref=None):
    n, w = add(s, ref, share); return b.evaluate(n, x2=None if s2 is None else add(s2, ref, share)[0], late=None if late is None else add(late, ref, share)[0], capital=w, turnover=None), n
# ------------------------------------------------------------------ risk use
def shape(z, n=500, m=100):
    z = z.values; o = np.full((len(z), 4), np.nan)
    for i in range(m, len(z)):
        p = z[max(0, i - n):i]; p = np.sort(p[np.isfinite(p)])
        if len(p) >= m: a, c = max(1, int(np.ceil(.05 * len(p)))), max(1, int(np.ceil(.01 * len(p)))); o[i] = np.quantile(p, .05), p[:a].mean(), np.quantile(p, .01), p[:c].mean()
    o[:, 1], o[:, 3] = np.minimum(o[:, 1], o[:, 0]), np.minimum(o[:, 3], o[:, 2]); return o
def risk_use(d, f0, f1):
    """Next-day loss limits (own past shape), score gain of f1 over f0, breaches; monthly miss of realised against forecast risk."""
    y, v = d.r.shift(-1), d.v.shift(-1); k = f0.notna() & f1.notna() & y.notna(); y, v, f = y[k], v[k], {"base": level(f0, v, 1)[k], "new": level(f1, v, 1)[k]}; O, S = {}, {}
    for n, g in f.items():
        s = np.sqrt(g); L = pd.DataFrame(shape(y / s) * s.values[:, None], y.index); fz = lambda a, V, E: -np.where(y <= V, V - y, 0.) / (a * E) + V / E + np.log(-E) - 1; ok = L.notna().all(axis=1); S[n] = (pd.Series(fz(.05, L[0], L[1]) + fz(.01, L[2], L[3]), y.index) / 2)[ok]
        q = (v / g); gm = q.groupby(q.index.to_period("M")); ms = (np.log(gm.mean()) / 2)[gm.count() >= 15]; O[n] = dict(breach95=int((y <= L[0])[ok].sum()), expected95=.05 * int(ok.sum()), breach99=int((y <= L[2])[ok].sum()), expected99=.01 * int(ok.sum()), monthly_miss=float(ms.abs().mean()), _m=ms.abs())
    s = mean_se((S["base"] - S["new"]).dropna()); w = mean_se((O["base"].pop("_m") - O["new"].pop("_m")).dropna(), 3); return dict(loss_limit_score_gain=s["gain"], loss_limit_se=s["se"], monthly_miss_smaller_by=w["gain"], monthly_miss_se=w["se"], **O)
def save(n, r): json.dump(b.clean(r), open(f"{OUT}/{n}.json", "w"), indent=1); return r
def load(n): return json.load(open(f"{OUT}/{n}.json"))
def show(r, *k): print({a: (round(r[a], 3) if isinstance(r[a], float) else r[a]) for a in (k or ("eq_pp", "se", "lo", "hi", "raw_pp", "twin_pp", "x2cost_pp", "late_pp", "without_best_year_pp", "worst_fall_mint", "worst_fall_new", "average_multiple", "window")) if a in r}, flush=True)
def chain(*L): """Fill: first series with a value wins."""; o = L[0]; [o := o.combine_first(x) for x in L[1:]]; return o
