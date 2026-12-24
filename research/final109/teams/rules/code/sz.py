"""Copied unchanged from p226/teams/volopt/code/sizes.py (importing that file pulls in modules whose names clash)."""
import numpy as np, pandas as pd
SD = lambda d, hl: np.sqrt((d.r ** 2).ewm(halflife=hl, min_periods=20, adjust=False).mean())
def med(d, n): s = SD(d, 20); return s, s.rolling(n, min_periods=100).median()
def regime(d, n): s, m = med(d, n); return pd.Series(np.where(s > m, .5, 1.), d.index).where(m.notna())
def conf(d, T, ppy, H=5):
    """Old constants (decide.py): 5-session results over 20-day risk, last 750, 5% mark adjusted by .01 x miss. Returns size / today's size."""
    s = SD(d, 20) * H ** .5; f = np.expm1(d.r.rolling(H).sum().shift(-H)); z = (f / s).values; n = len(z); al = .05; q = np.full(n, np.nan); pend = {}; sc = []
    for i in range(n):
        j = i - H
        if j >= 0 and np.isfinite(z[j]):
            sc.append(z[j])
            if j in pend: al = float(np.clip(al + .01 * (.05 - (z[j] < pend[j])), .005, .2))
        if len(sc) > 250: pend[i] = q[i] = np.quantile(sc[-750:], al)
    new = (1.645 * T * (H / ppy) ** .5 / (np.maximum(-q, .2) * s)).clip(upper=1); old_ = (T / (SD(d, 20) * ppy ** .5)).clip(upper=1); return (new / old_).clip(0, 2)
