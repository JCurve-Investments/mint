"""Professional-research team: shared parts. Data end 2025-06-30. Books are monthly unless said; income above T-bills."""
import json, os, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy import stats as st
sys.path[:0] = ["/home/user/mint/research/p226", "/home/user/mint/research/resolve153"]; import bench as b, res
HERE = os.path.dirname(os.path.abspath(__file__)); D_ = "/tmp/e8/raw/fund1_pros"; J = f"{D_}/jkp"; END = pd.Timestamp("2025-07-01"); OUT = f"{D_}/parts"; os.makedirs(OUT, exist_ok=True)
C = "usa gbr deu fra jpn aus can che swe dnk nor fin esp ita nld bel hkg sgp".split(); FOUR = ["value", "momentum", "quality", "low_risk"]
TURN = dict(value=3.5, quality=3.5, profitability=4, investment=4, low_leverage=3, size=3, debt_issuance=4, accruals=5, low_risk=5, momentum=10.2, profit_growth=12, seasonality=14, short_term_reversal=36)
TAX = dict(gbr=.0025, fra=.0015, ita=.0005, esp=.001, hkg=.001, che=.00075)
FIXED = .01 + .15 * .025 + .005                      # lending, dividend tax, financing: a year for one bought and one sold
side = lambda c: .001 + TAX.get(c, 0)
def ycost(c, theme): return TURN[theme] * side(c) + FIXED
def me(i): return pd.DatetimeIndex(i).normalize() + pd.offsets.MonthEnd(0)
def themes():
    d = pd.read_parquet(f"{J}/themes_m.parquet"); d = d[d.location.isin(C)]; assert d.date.max() < END; P = d.pivot_table(index="date", columns=["location", "name"], values="ret", observed=True); P.index = me(P.index); return P
def market(): d = pd.read_parquet(f"{J}/mkt_m.parquet"); d = d[d.location.isin(C)]; assert d.date.max() < END; P = d.pivot_table(index="date", columns="location", values="ret", observed=True); P.index = me(P.index); return P
def beta(R, m, w=36, mp=24):
    """Past slope of each column on the market series/frame, known a month before use."""
    m = m.reindex(R.index); return (R.rolling(w, min_periods=mp).cov(m) if False else pd.DataFrame({c: R[c].rolling(w, min_periods=mp).cov(m) for c in R}, index=R.index)).div(m.rolling(w, min_periods=mp).var(), axis=0).shift(1)
def hedged(P, M, on=True):
    """Country-theme returns less past beta x market; second output: yearly-cost-free monthly hedge cost."""
    H, K, B = {}, {}, {}
    for c in C:
        R = P[c]; be = beta(R, M[c]) if on else R * 0; h = R - be.mul(M[c].reindex(R.index), axis=0); k = be.diff().abs() * .0003
        for t in R: H[c, t], K[c, t], B[c, t] = h[t], k[t].fillna(0), be[t]
    f = lambda x: pd.DataFrame(x); return f(H), f(K), f(B)
def sr(x, ppy=12, L=None, B=4000, seed=5):
    x = np.asarray(pd.Series(x).dropna(), float); n = len(x); L = L or max(1, round(ppy / 2)); 
    if n < 3 * L: return None
    s = b._sums([x, x * x], L, B, seed); q = s[0] / np.sqrt(np.maximum(s[1] - s[0] ** 2, 1e-18)) * ppy ** .5; v = x.mean() / x.std() * ppy ** .5; e = float(q.std()); return dict(sr=float(v), se=e, p=float(st.norm.sf(v / e)), lo=float(v - 1.645 * e), hi=float(v + 1.645 * e), n=n)
def diff(a, c, ppy=12, L=6, B=4000, seed=5):
    z = pd.concat([a, c], axis=1).dropna(); x, y = z.values.T; s = b._sums([x, x * x, y, y * y], L, B, seed); q = lambda m, v: m / np.sqrt(np.maximum(v - m * m, 1e-18)) * ppy ** .5; d = q(s[0], s[1]) - q(s[2], s[3]); v = q(x.mean(), (x * x).mean()) - q(y.mean(), (y * y).mean()); return dict(diff=float(v), se=float(d.std()), p=float(st.norm.sf(v / d.std())))
def periods(x, ppy=12):
    o = {f"{d}s": sr(x[str(d):str(d + 9)], ppy) for d in range(1960, 2030, 10)}; o |= {"to_2004": sr(x[:"2004"], ppy), "2005_2014": sr(x["2005":"2014"], ppy), "from_2015": sr(x["2015":], ppy), "from_2020": sr(x["2020":], ppy), "from_2005": sr(x["2005":], ppy), "all": sr(x, ppy)}; return {k: v for k, v in o.items() if v}
def mint_m(): m = b.mint()["best"]; return (1 + m["2015-08":]).resample("ME").prod() - 1
def beside_m(net, net2, share=.2, start=None):
    """Monthly: MINT plus the book at `share` of MINT's risk; size from past months only (at least 24), one month old, same size for both cost levels."""
    m = mint_m(); m = m[start:] if start else m; v = net.rolling(36, min_periods=24).std().shift(1).reindex(m.index); w = (share * m.std() / v); a = m + w * net.reindex(m.index); a2 = m + w * net2.reindex(m.index); k = a.notna(); g = b.gain(m[k], a[k], 12, 3); g["x2"] = b.gain(m[k], a2[k], 12, 3)["gain"]; g["link"] = float(np.corrcoef(m[k], net.reindex(m.index)[k])[0, 1]); g["months"] = int(k.sum()); g["mint_sr"] = b.sharpe(m[k], 12); g["new_sr"] = b.sharpe(a[k], 12); g["fall_mint"], g["fall_new"] = 100 * b.drawdown(m[k]), 100 * b.drawdown(a[k]); worst = m[k].nsmallest(12).index; g["book_in_mints_12_worst_months_sr_units"] = float((net / v).reindex(worst).mean() * 12 ** .5); g["by_year"] = {int(y): round(100 * float(z.sum()), 2) for y, z in (a[k] * m[k].std() / a[k].std() - m[k]).groupby(a[k].index.year)}; return g
def scaled(x, target=.1): v = x.rolling(36, min_periods=24).std().shift(1); return x * target / 12 ** .5 / v
def save(n, o): json.dump(b.clean(o), open(f"{OUT}/{n}.json", "w"), indent=1)
f = lambda r: "-" if not r else f"{r['sr']:+.2f}({r['se']:.2f})"
def show(n, P): print(n, {k: f(v) for k, v in P.items()}, flush=True)
def record(net, net2, gross, start="2005"):
    return dict(primary=sr(net[start:]), doubled=sr(net2[start:]), gross=sr(gross[start:]), periods=periods(net), gross_periods=periods(gross), mint=beside_m(net, net2))
