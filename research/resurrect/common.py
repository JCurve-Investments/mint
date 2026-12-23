"""RESURRECT-1 shared parts. Daily series only, all data before 2025-07-01. Run from any folder except research/ (a folder there is called bottleneck and confuses pandas)."""
import json, os
import numpy as np, pandas as pd
from scipy import stats as st
RAW = os.environ.get("E8_RAW", "/tmp/e8/raw"); END = pd.Timestamp("2025-07-01"); D = pd.Timedelta(days=1); BLOCK = 91


def best(start=None, end=None):
    """Version 1 + SPLIT-1, the best known system. Daily net return of the account (best) and of its parts before weighting (btc, carry, gold; the account holds half of each)."""
    x = pd.read_parquet(f"{RAW}/t3/best.parquet").fillna(0); assert x.index.max() < END; return x[start:end]
def sharpe(x, ppy=365): x = np.asarray(x, float); s = x.std(); return float(x.mean() / s * ppy ** .5) if s > 0 else 0.
def drawdown(x): e = np.cumprod(1 + np.asarray(x, float)); return float((e / np.maximum.accumulate(np.r_[1, e])[1:] - 1).min())
def cagr(x, ppy=365): x = np.asarray(x, float); return float(np.prod(1 + x) ** (ppy / len(x)) - 1)


def _sums(cols, L, B, seed):
    X = np.asarray(cols, float); n = X.shape[1]; k = n // L; C = np.c_[np.zeros(len(X)), np.cumsum(X, 1)]
    a = np.random.default_rng(seed).integers(0, n - L + 1, (B, k)); return (C[:, a + L] - C[:, a]).sum(2) / (k * L)
def gain(base, new, ppy=365, L=BLOCK, B=10000, seed=1):
    """new against base after new is scaled to base's risk: points a year, block-bootstrap error, one-sided p (new better), 90% range, and the smallest gain found 80% of the time at 5% one-sided."""
    x, y = np.asarray(base, float), np.asarray(new, float); assert len(x) == len(y)
    f = lambda mx, xx, my, yy: 100 * ppy * (my / np.sqrt(yy - my * my) * np.sqrt(xx - mx * mx) - mx)
    v = float(f(x.mean(), (x * x).mean(), y.mean(), (y * y).mean())); s = f(*_sums([x, x * x, y, y * y], L, B, seed)); c = s - s.mean()
    return dict(gain=v, se=float(s.std()), p=float((c >= v).mean()), range90=[v - float(np.quantile(c, .95)), v - float(np.quantile(c, .05))], visible80=2.49 * float(s.std()), days=len(x))
def mean_test(x, ppy=365, L=BLOCK, B=10000, seed=1):
    """Mean of a series, points a year, with block-bootstrap error and one-sided p (above zero)."""
    x = np.asarray(x, float); s = _sums([x], L, B, seed)[0]; v = x.mean(); return dict(mean=float(100 * ppy * v), se=float(100 * ppy * s.std()), p=float((s - s.mean() >= v).mean()), sharpe=sharpe(x, ppy), n=len(x))
def twin(mult, active):
    """The clue-free twin of a changing multiplier: its own average over the active days, held constant. Compare with this to separate exposure from intelligence."""
    return float(np.asarray(mult, float)[np.asarray(active, bool)].mean())


def power(true, se, alpha=.05): return float(st.norm.sf(st.norm.isf(alpha) - true / se))
def years_needed(true, se, years, alpha=.05, want=.8): return float(years * ((st.norm.isf(alpha) + st.norm.isf(1 - want)) * se / true) ** 2)
def holm(p):
    k = sorted(p, key=p.get); q = 0.; o = {}
    for i, a in enumerate(k): q = max(q, min(1., p[a] * (len(k) - i))); o[a] = q
    return o
def save(folder, name, obj):
    os.makedirs(f"{folder}/out", exist_ok=True); json.dump(obj, open(f"{folder}/out/{name}.json", "w"), indent=1, default=lambda v: round(float(v), 5) if np.isscalar(v) else str(v)); print("##", name, json.dumps(obj, default=lambda v: round(float(v), 4) if np.isscalar(v) else str(v))[:3000], flush=True)
