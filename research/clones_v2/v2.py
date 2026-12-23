"""SHADOW CLONE V2 shared code."""
import json, os, sys, numpy as np, pandas as pd
from numba import njit
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, os.path.join(H_, "..", "clones5"), os.path.join(H_, "..", "confidence")]
import clones as K
from base4 import *
import partb, partd
OUT = os.path.join(H_, "out")
def save(n, o): json.dump(o, open(f"{OUT}/{n}.json", "w"), indent=1, default=lambda v: round(float(v), 5)); print("##", n, json.dumps(o, default=lambda v: round(float(v), 3)))
def ybar(p):
    r = json.load(open(f"{RAW}/{p}.json"))["chart"]["result"][0]; q = r["indicators"]["quote"][0]; ix = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(r["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize(); a = pd.DataFrame(dict(open=q["open"], close=q["close"], volume=q["volume"], adj=r["indicators"].get("adjclose", [{}])[0].get("adjclose") or q["close"]), ix); a = a[a.close > 0].dropna(subset=["close"]); a = a[~a.index.duplicated()]; assert a.index.max() < END; return a
sh = lambda x, n=252: float(x.mean() / x.std() * n ** .5) if x.std() > 0 else 0.
def scaled(b, c): return c * (b.std() / c.std() if c.std() > 0 else 1.) - b
def gain1(b, c): return 25200 * float(scaled(b, c).mean())
def test(x, ppy, L=None):
    """Mean of a dated series: block bootstrap (91 calendar days), halves."""
    x = x.dropna(); L = L or max(2, round(91 / 365 * ppy)); v = x.values; n = len(v); C = np.r_[0, np.cumsum(v)]; g = np.random.default_rng(97); i = g.integers(0, n - L + 1, (6000, n // L)); m = (C[i + L] - C[i]).sum(1) / (n // L * L); return dict(mean=float(v.mean()), se=float(m.std()), p=float((m - m.mean() >= v.mean()).mean()), halves=[float(v[:n // 2].mean()), float(v[n // 2:].mean())], n=n)
