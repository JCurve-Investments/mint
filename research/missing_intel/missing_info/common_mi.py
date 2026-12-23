"""Shared helpers for MI-1 track D."""
import os, sys, subprocess, io
import numpy as np, pandas as pd
from scipy.stats import norm
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
for p in ("research/timemachine", "research/timemachine/data", "research/v2/p1", "research/v2/p2", "research/v3/unified"): sys.path.insert(0, os.path.join(ROOT, p))
RAW = os.environ.get("MI1_RAW", "/tmp/mi1/missing_info"); END = pd.Timestamp("2025-06-30"); SEED = 20261223

def branch_csv(branch, path, **k):
    b = subprocess.run(["git", "-C", ROOT, "show", f"origin/claude/project-thread-{branch}:{path}"], capture_output=True, check=True).stdout
    return pd.read_csv(io.BytesIO(b), **k)

def boot(x, block, stat=None, reps=5000, seed=SEED):
    """Moving-block bootstrap. x: (n,) or (n,k). stat maps an array to a number (default mean)."""
    x = np.asarray(x, float); n = len(x); stat = stat or (lambda a: a.mean()); rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block)); st = rng.integers(0, n - block + 1, (reps, nb))
    ix = (st[:, :, None] + np.arange(block)).reshape(reps, -1)[:, :n]
    if x.ndim == 1 and stat.__name__ == "<lambda>": d = x[ix].mean(1)
    else: d = np.array([stat(x[i]) for i in ix])
    return dict(n=n, est=float(stat(x)), ci90=[float(np.quantile(d, .05)), float(np.quantile(d, .95))], p=float((d <= 0).mean()), mde80=float(2.49 * d.std()))

def b76(F, K, T, v, cp):
    """Undiscounted Black-76 price and delta."""
    s = v * np.sqrt(T); d1 = (np.log(F / K) + s * s / 2) / s; w = np.where(np.asarray(cp) == "C", 1.0, -1.0)
    return w * (F * norm.cdf(w * d1) - K * norm.cdf(w * (d1 - s))), w * norm.cdf(w * d1)

def iv(price, F, K, T, cp):
    """Vectorised bisection. NaN outside no-arbitrage bounds."""
    price, F, K, T = (np.asarray(a, float) for a in (price, F, K, T)); lo, hi = np.full(len(price), .02), np.full(len(price), 6.0)
    bad = ~((price > b76(F, K, T, lo, cp)[0]) & (price < b76(F, K, T, hi, cp)[0]))
    for _ in range(45):
        m = (lo + hi) / 2; up = b76(F, K, T, m, cp)[0] < price; lo = np.where(up, m, lo); hi = np.where(up, hi, m)
    return np.where(bad, np.nan, (lo + hi) / 2)

def wmed(x, w):
    k = np.isfinite(x); x, w = np.asarray(x)[k], np.asarray(w)[k]
    if not len(x): return np.nan
    o = np.argsort(x); c = np.cumsum(w[o]); return float(x[o][np.searchsorted(c, c[-1] / 2)])

def perf(r, ppy):
    """Return stats for periodic simple returns on capital (additive book, no compounding of short records)."""
    r = np.asarray(r, float); e = np.cumprod(1 + r); pk = np.maximum.accumulate(np.r_[1, e])[1:]; sd = r.std()
    return dict(ann=float(r.mean() * ppy), vol=float(sd * np.sqrt(ppy)), sharpe=float(r.mean() / sd * np.sqrt(ppy)) if sd else 0., maxdd=float((e / pk - 1).min()), worst=float(r.min()),
                skew=float(((r - r.mean()) ** 3).mean() / sd ** 3) if sd else 0.)
