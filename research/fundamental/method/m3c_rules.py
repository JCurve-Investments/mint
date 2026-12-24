"""Rules used by m3c.py, for import."""
from mlib import *
import itertools
M = b.mint(); r = b.rets().reindex(M.index).fillna(0); rf = pd.read_csv("/tmp/e8/raw/t3/dtb3.csv"); rf.columns = ["d", "y"]; rf["d"] = pd.to_datetime(rf.d); rf = pd.to_numeric(rf.set_index("d").y, errors="coerce"); rf = rf[rf.index < b.END].reindex(pd.date_range("2014-01-01", "2025-06-30")).ffill().bfill() / 36500
P = b.rets(); full = P[["btc", "gold"]].fillna(0); full = full[full.index >= "2014-01-01"]
def btc_rule(x, L, tgt, cost=.001, ppy=365, cap=.85):
    lp = np.log1p(x).cumsum(); on = (lp > lp.shift(L)).astype(float); v = (x ** 2).ewm(halflife=20, min_periods=20).mean() ** .5 * ppy ** .5; w = on * ((tgt / v).clip(upper=cap) if tgt else cap); w = w.shift(1).fillna(0); return w * (x - rf.reindex(x.index).fillna(0) * 365 / ppy) - w.diff().abs().fillna(0) * cost
def gold_rule(x, f, s, tgt=.12, cost=.0005, ppy=252, cap=.85):
    p = (1 + x).cumprod(); on = (p.rolling(f).mean() > p.rolling(s).mean()).astype(float); v = (x ** 2).ewm(halflife=20, min_periods=20).mean() ** .5 * ppy ** .5; w = (on * (tgt / v).clip(upper=cap)).shift(2).fillna(0); return w * (x - rf.reindex(x.index).fillna(0) * 365 / ppy) - w.diff().abs().fillna(0) * cost
Ls = (10, 15, 20, 30, 45, 60, 90, 120, 150, 200); Ts = (.25, .4, None); FS = [(f, s) for f in (20, 30, 50, 70, 100) for s in (100, 150, 200, 250, 300) if f < s]
gd = P.gold.dropna(); gd = gd[(gd != 0)]
def grid(fb, fg): return pd.DataFrame({(L, t): btc_rule(fb, L, t) for L in Ls for t in Ts}), pd.DataFrame({q: gold_rule(fg, *q) for q in FS})
SR = lambda x, ppy=365: x.mean(0) / x.std(0) * ppy ** .5
