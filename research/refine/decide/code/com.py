import sys, os, json, numpy as np, pandas as pd
os.environ.setdefault("E8_RAW", "/tmp/e8/raw"); sys.path.insert(0, "/home/user/mint/research/refine/bench")
from dd import *
from numba import njit
OUT = "/home/user/mint/research/refine/decide/out"; W = {"since2015": ("2015-10-01", "2025-06-30"), "since2020": ("2020-01-01", "2025-06-26")}
def save(n, o): json.dump(clean(o), open(f"{OUT}/{n}.json", "w"), indent=1)
def pair(a, b, c, B=2000):
    """a = MINT, b = plain version, c = T-bills. Points a year MINT earns more, raw and after b is resized to a's spread; 91-day blocks."""
    a, b, c = (np.asarray(z, float) for z in (a, b, c)); k = (a - c).std() / max((b - c).std(), 1e-9); d1 = a - b; d2 = (a - c) - k * (b - c); j = boot(len(a), B); f = lambda d: [36500 * d.mean(), 36500 * d[j].mean(1).std()]
    sh = lambda z: float((z - c).mean() / (z - c).std() * 365 ** .5); return dict(raw=f(d1), equal_risk=f(d2), sharpe_mint=sh(a), sharpe_plain=sh(b), fall_plain=100 * float(mdd(b)), fall_plain_equal_risk=100 * float(mdd(c + k * (b - c))), fall_mint=100 * float(mdd(a)))
def spells(on):
    """list of (start, end) with on True in [start, end)"""
    x = np.diff(np.r_[0, np.asarray(on, int), 0]); return list(zip(np.flatnonzero(x == 1), np.flatnonzero(x == -1)))
