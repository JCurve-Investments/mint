"""Shared parts of news_vol: hourly prices, volatility forecasts, scores."""
import glob, io, os, sys, warnings, zipfile; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
from common import *
OUTN = f"{RAW}/news_vol"; os.makedirs(OUTN, exist_ok=True); LAM = .9659363289248456; COINS = "ADA AVAX BCH DOGE DOT LINK LTC SOL XRP".split()
def hours(s):
    """Close of each hour by its closing time, last value kept through gaps."""
    f = f"{OUTN}/h_{s}.pkl"
    if os.path.exists(f): return pd.read_pickle(f)
    L = []
    for z in sorted(glob.glob(f"{RAW}/spot/*.zip" if s == "BTC" else f"{RAW}/coins/{s}/*.zip")):
        q = zipfile.ZipFile(z); x = pd.read_csv(io.BytesIO(q.read(q.namelist()[0])), header=None, usecols=[0, 1, 2, 3, 4]); x = x[pd.to_numeric(x[0], errors="coerce").notna()].astype(float); L.append(x)
    x = pd.concat(L); t = x[0].where(x[0] < 1e14, x[0] / 1000); x.index = pd.to_datetime(t, unit="ms") + pd.Timedelta(hours=1); x = x[[2, 3, 4]].set_axis(["h", "l", "c"], axis=1); x = x[~x.index.duplicated()].asfreq("h"); x["c"] = x.c.ffill(); x["h"], x["l"] = x.h.fillna(x.c), x.l.fillna(x.c); x = x[x.index < END]; x.to_pickle(f); return x
def daily(s):
    """By midnight that starts the day: ret and rv of the day that starts there; r_1 and v_1 belong to the day just ended."""
    if s == "GOLD":
        g = pd.read_csv(f"{OUTN}/gld.csv", index_col=0, parse_dates=True); g = g[~g.index.duplicated() & (g.index < END)]; k = g.adj / g.close; r = np.log(g.adj).diff(); on = np.log(g.open * k / g.adj.shift(1)); d = pd.DataFrame(dict(r_1=r, v_1=on ** 2 + np.log(g.high / g.low) ** 2 / (4 * np.log(2)))); d = d.dropna(); d["v_1"] = d.v_1.clip(lower=1e-7)
    else: c = np.log(hours(s).c); r = c.diff(); k = (r.index - pd.Timedelta(hours=1)).normalize() + D; g = r.groupby(k); d = pd.DataFrame(dict(r_1=g.sum(), v_1=(r ** 2).groupby(k).sum(), n=g.count())); d = d[(d.n >= 20) & (d.v_1 > 1e-8)].drop(columns="n")
    d["ret"], d["rv"] = d.r_1.shift(-1), d.v_1.shift(-1); return d
def level(f, rv):
    """Multiply by the forecast's own past ratio of truth to forecast (250 days, at least 60)."""
    return f * (rv / f).shift(1).rolling(250, min_periods=60).mean()
def feats(d, iv=None):
    X = pd.DataFrame(dict(h1=np.log(d.v_1), h5=np.log(d.v_1.rolling(5).mean()), h22=np.log(d.v_1.rolling(22).mean())))
    if iv is not None: X["iv"] = np.log(iv.reindex(d.index).ffill(limit=3)) * 2
    return X
def ols(X, y): return np.linalg.lstsq(np.c_[np.ones(len(X)), X], y, rcond=None)[0]
def lin(X, b): return np.exp(np.c_[np.ones(len(X)), X] @ b)
def ewma(d): return (d.r_1 ** 2).ewm(alpha=1 - LAM, min_periods=30).mean()
def frozen(): d = daily("BTC"); X = feats(d); k = X.notna().all(axis=1) & d.rv.notna() & (d.index < "2021-12-31"); return ols(X[k].values, np.log(d.rv[k]).values)
def yearly(d, X, first):
    """Refit every January on the past only."""
    o = pd.Series(np.nan, d.index); y = np.log(d.rv); ok = X.notna().all(axis=1)
    for a in range(first, 2026): tr = ok & y.notna() & (d.index < pd.Timestamp(f"{a}-01-01") - 2 * D); te = ok & (d.index.year == a); o[te] = lin(X[te].values, ols(X[tr].values, y[tr].values))
    return o
def ivs(s):
    if s == "BTC": v = pd.read_csv(f"{RAW}/btc_atm_iv_1d.csv", index_col=0, parse_dates=True).iloc[:, 0]; return v / 365 ** .5
    v = pd.read_csv(f"{RAW}/b1/GVZ.csv", index_col=0, parse_dates=True).close; return (v[v.index < END] / 100 / 252 ** .5).shift(1)
def forecasts(s, b=None):
    """Variance of the next day by forecast name, all with the same level correction."""
    d = daily(s); F = {"today": ewma(d)}
    if s in ("BTC", "GOLD"): F["HAR"] = yearly(d, feats(d), 2019 if s == "BTC" else 2010); F["HAR+option"] = yearly(d, feats(d, ivs(s)), 2020 if s == "BTC" else 2010)
    else: X = feats(d); F["HAR"] = pd.Series(lin(X.values, b), d.index)
    return d, pd.DataFrame({k: level(v, d.rv) for k, v in F.items()})
def miss(d, f):
    """By month: |log(realised risk / target)| of a position held at target risk by forecast f; and its return."""
    k = f.notna() & d.rv.notna(); q = (d.rv / f)[k]; g = q.groupby(q.index.to_period("M")); m = np.log(g.mean()) / 2; return m[g.count() >= 15]
def limits(z, n=500, m=90):
    """Past quantile and shortfall (5%, 1%) of standardised results, known before each day."""
    z = z.values; o = np.full((len(z), 4), np.nan)
    for i in range(len(z)):
        p = z[max(0, i - n):i]; p = p[np.isfinite(p)]
        if len(p) >= m: s = np.sort(p); a = max(1, int(np.ceil(.05 * len(s)))); b = max(1, int(np.ceil(.01 * len(s)))); o[i] = np.quantile(s, .05), s[:a].mean(), np.quantile(s, .01), s[:b].mean()
    o[:, 1] = np.minimum(o[:, 1], o[:, 0]); o[:, 3] = np.minimum(o[:, 3], o[:, 2]); return o
def fz(y, v, e, a): hit = np.where(np.asarray(y) <= np.asarray(v), v - y, 0.); return pd.Series(-hit / (a * e) + v / e + np.log(-e) - 1, y.index)
def books():
    """MINT's own holdings by midnight: mean of the four Bitcoin books and the gold rule (shares of each sleeve), built once by positions.py."""
    return pd.read_pickle(f"{OUTN}/pos.pkl")
