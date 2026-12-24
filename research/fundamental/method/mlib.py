"""Shared parts of the method team."""
import os, sys, json, glob
os.environ.setdefault("E8_RAW", "/tmp/e8/raw"); sys.path.insert(0, "/home/user/mint/research/p226"); import bench as b
import numpy as np, pandas as pd
from scipy import stats as st
OUT = os.path.dirname(os.path.abspath(__file__)) + "/results.json"; BLK = 91
def save(key, o):
    r = json.load(open(OUT)) if os.path.exists(OUT) else {}; r[key] = b.clean(o); json.dump(r, open(OUT, "w"), indent=1)
def alpha(d, C, L=BLK):
    """d: [days] or [days, series]; C: [days, controls]. Alpha in points a year, block-clustered error, t. Days with nan in d are dropped (one series) ."""
    d = np.asarray(d, float); one = d.ndim == 1; d = d[:, None] if one else d; X = np.c_[np.ones(len(C)), C]; X = X[:, np.r_[True, X[:, 1:].std(0) > 1e-12]]; n = len(X); Q = np.linalg.pinv(X.T @ X); B = Q @ (X.T @ d); e = d - X @ B; u = (X @ Q[0])[:, None] * e; G = max(5, n // L); id_ = np.minimum(np.arange(n) * G // n, G - 1); s = np.zeros((G, d.shape[1])); np.add.at(s, id_, u); se = np.sqrt((s ** 2).sum(0) * G / (G - 1)); a = 36500 * B[0]; se = 36500 * np.maximum(se, 1e-15)
    return (a[0], se[0], a[0] / se[0]) if one else (a, se, a / se)
def controls(M):
    r = b.rets().reindex(M.index).fillna(0); return np.c_[M.best, M.h_btc * r.btc, M.gold, r.btc, r.gold.shift(1).fillna(0)]
_X = np.linspace(-6, 6, 2401)
def chance(x, s, mu=-.15, tau=.25):
    """RESOLVE-153's own shrunken chance of being above zero (t5 prior, reward-for-risk scale)."""
    w = st.t.pdf((_X - mu) / tau, 5); L = st.norm.pdf((np.atleast_1d(x)[:, None] - _X) / np.atleast_1d(s)[:, None]) * w; return L[:, _X > 0].sum(1) / L.sum(1)
