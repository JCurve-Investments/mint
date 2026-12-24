"""STRENGTH-1 shared parts: data without any date after 30 June 2025, country sets, costs, the monthly book, block-bootstrap statistics."""
import json, os, sys, urllib.parse, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy import stats as st
RAW = os.environ.get("E8_RAW", "/tmp/e8/raw"); JKP = os.environ.get("JKP", "/home/user/raw/jkp"); END = pd.Timestamp("2025-07-01"); HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f"{HERE}/out"
SAME = dict(US=["usa"], GB=["gbr"], DE=["deu"], FR=["fra"], JP=["jpn"], HK=["hkg"], IN=["ind"], BR=["bra"], AU=["aus"], CA=["can"], KR=["kor"], TW=["twn"], CH=["che"], ZA=["zaf"], MX=["mex"], NORDIC=["swe", "dnk", "nor", "fin"], SOUTH=["esp", "ita", "nld"])
SHORTABLE = "usa gbr deu fra jpn aus can che swe dnk nor fin esp ita nld bel hkg sgp".split()
RICH = set(SHORTABLE + "aut irl nzl isr prt lux isl".split()); USED = {c for v in SAME.values() for c in v}
TAX = dict(gbr=.0025, fra=.0015, ita=.0005, esp=.001, hkg=.001, che=.00075, kor=.001, twn=.0015, ind=.001, zaf=.00125)
COSTS = dict(none=dict(tr=(0, 0), br=(0, 0), wh=0, tax=0), light=dict(tr=(.0005, .0005), br=(.005, .005), wh=0, tax=0), base=dict(tr=(.001, .0025), br=(.01, .03), wh=.15, tax=1), heavy=dict(tr=(.002, .005), br=(.025, .06), wh=.25, tax=1))
def me(ix): return pd.DatetimeIndex(ix) + pd.offsets.MonthEnd(0)
_A = None
def jkp(name="ret_12_1", weighting="vw_cap", minn=20):
    """Monthly long-short returns, months x countries; months with fewer than minn shares on the smaller side are missing."""
    global _A
    if _A is None: _A = pd.read_parquet(f"{JKP}/all_m.parquet"); assert _A.date.max() < END
    x = _A[(_A.name == name) & (_A.weighting == weighting)]; x = x[x.n_stocks_min >= minn]; P = x.pivot(index="date", columns="location", values="ret"); P.index = me(P.index); return P
def daily():
    d = pd.read_parquet(f"{JKP}/mom_d.parquet"); assert d.date.max() < END; d = d[d.n_stocks_min >= 20]; return d.pivot(index="date", columns="location", values="ret")
def legs(c, minn=20):
    x = pd.read_csv(f"{JKP}/pf/{c}.zip", parse_dates=["date"]); x = x[x.date < END]; R = x.pivot(index="date", columns="pf", values="ret"); N = x.pivot(index="date", columns="pf", values="n"); R = R[N.min(axis=1) >= minn]; R.index = me(R.index); return R
def market():
    x = pd.read_csv(f"{JKP}/mkt.zip", parse_dates=["date"]); x = x[x.date < END]; P = x.pivot(index="date", columns="location", values="ret"); P.index = me(P.index); return P
def yearly_cost(c, level, turn):
    """Cost of a book with one unit bought and one sold in country c, a year. turn: units traded a year (buys plus sells, both sides)."""
    k = COSTS[level]; i = 0 if c in RICH else 1; return turn * (k["tr"][i] + k["tax"] * TAX.get(c, 0)) + k["br"][i] + k["wh"] * .025
def book(P, groups=None, per=12, min_groups=1, look=36, minlook=24):
    """Equal risk over groups; the whole then scaled by its own past spread. P: returns after costs."""
    G = P if groups is None else pd.DataFrame({g: P[[c for c in v if c in P]].mean(axis=1) for g, v in groups.items()}); v = G.rolling(look, min_periods=minlook).std().shift(1); Z = (G / v).where(v > 0); Z = Z[Z.notna().sum(axis=1) >= min_groups]; m = Z.mean(axis=1); s = m.expanding(24).std().shift(1); return (m / s).dropna() * .1 / per ** .5
def daily_book(X, sig=None):
    """Daily book over countries. Sizes are set once a month from the spread of the past two years and kept; a closed market earns nothing that day and its money is not moved elsewhere (amendment 1). sig: gross returns used for sizing. Returns book and sizes."""
    sig = X if sig is None else sig; v = sig.rolling(504, min_periods=250).std().shift(2); on = X.notna().rolling(25, min_periods=1).sum() >= 8; W = (1 / v).where(on); W = W.div(W.sum(axis=1), axis=0); f = pd.Series(W.index.month, W.index).diff().fillna(1) != 0; W = W.where(f, np.nan).where(~(f.values[:, None] & W.isna().values), 0.).ffill(); return (W * X.fillna(0)).sum(axis=1)[W.sum(axis=1) > 0], W
def boot_sr(x, ppy=12, L=6, B=5000, seed=3, null=0.):
    """Reward for risk a year, circular block bootstrap error, one-sided p, 90% range."""
    x = np.asarray(pd.Series(x).dropna(), float); n = len(x); k = int(np.ceil(n / L)); g = np.random.default_rng(seed); i = (g.integers(0, n, (B, k))[:, :, None] + np.arange(L)).reshape(B, -1)[:, :n] % n; y = x[i]; q = y.mean(1) / y.std(1) * ppy ** .5; v = x.mean() / x.std() * ppy ** .5; e = q.std(); return dict(sr=float(v), se=float(e), p=float(st.norm.sf((v - null) / e)), lo=float(v - 1.645 * e), hi=float(v + 1.645 * e), months=n)
def diff_sr(a, b, ppy=12, L=6, B=5000, seed=3):
    """Difference in reward for risk of two series on the same dates."""
    z = pd.concat([a, b], axis=1).dropna().values; n = len(z); k = int(np.ceil(n / L)); g = np.random.default_rng(seed); i = (g.integers(0, n, (B, k))[:, :, None] + np.arange(L)).reshape(B, -1)[:, :n] % n; y = z[i]; q = y.mean(1) / y.std(1) * ppy ** .5; d = q[:, 0] - q[:, 1]; v = z.mean(0) / z.std(0) * ppy ** .5; e = d.std(); return dict(diff=float(v[0] - v[1]), se=float(e), p=float(st.norm.sf((v[0] - v[1]) / e)), n=n)
def holm(p):
    o = np.argsort(p); m = len(p); a = np.maximum.accumulate([min(1, p[i] * (m - j)) for j, i in enumerate(o)]); r = np.empty(m); r[o] = a; return r.tolist()
def clean(o):
    if isinstance(o, dict): return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [clean(v) for v in o]
    if isinstance(o, (np.floating, float)): return None if not np.isfinite(o) else round(float(o), 5)
    if isinstance(o, np.integer): return int(o)
    return o
def save(n, o): os.makedirs(OUT, exist_ok=True); json.dump(clean(o), open(f"{OUT}/{n}.json", "w"), indent=1)
