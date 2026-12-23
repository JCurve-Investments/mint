"""Fix C: one-clue-at-a-time learner (PREREG_STAGE2). walk() is shared by the made-up tests and the one real retrial."""
import os, sys, math, json, types
import numpy as np
from statistics import NormalDist
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sim"))

def big_move(ret, vol):
    """Direction of the largest move of the last 10 days, in units of the volatility known the day before."""
    z = np.zeros(len(ret)); z[1:] = np.nan_to_num(ret[1:] / vol[:-1]); s = np.zeros(len(ret))
    for i in range(10, len(ret)):
        w = z[i - 9:i + 1]; s[i] = np.sign(w[np.argmax(np.abs(w))])
    return s

def shock_sign(ret, vol):
    """+1/-1 for 10 days after the latest day beyond 2 daily volatilities (volatility known the day before)."""
    n = len(ret); s = np.zeros(n); last, sg = -99, 0
    for i in range(1, n):
        if np.isfinite(ret[i]) and np.isfinite(vol[i - 1]) and abs(ret[i]) > 2 * vol[i - 1]: last, sg = i, np.sign(ret[i])
        s[i] = sg if i - last < 10 else 0
    return s

def nw(x, y, L=20):
    x = x - x.mean(); sxx = (x * x).sum()
    if sxx <= 0: return 0., 0.
    b = (x * y).sum() / sxx; u = x * (y - y.mean() - b * x); g = (u * u).sum()
    for l in range(1, L + 1): g += 2 * (1 - l / (L + 1)) * (u[l:] * u[:-l]).sum()
    return b, b * sxx / math.sqrt(max(g, 1e-30))

def rank(x):
    o = np.argsort(np.argsort(x)); return np.sqrt(12) * ((o + .5) / len(x) - .5)

def walk(days, X, y, known, ret, vol, start, refit, ranked=False, min_rows=500, big=False, alpha=.05):
    """X: {name: values known at the decision}; y: next executed move in daily volatilities; known[i]: day index on which y[i] is known."""
    sh = big_move(ret, vol) if big else shock_sign(ret, vol); Z = {k: v for k, v in X.items()} | {k + " x shock": v * sh for k, v in X.items()}
    names = list(Z); M = np.column_stack([Z[k] for k in names]); z = NormalDist().inv_cdf(1 - alpha / 2 / len(names)); n = len(days)
    act = np.zeros((n, len(names)), bool); f = np.zeros(n); cur = []; last = None
    for i in range(n):
        if days[i] < start: continue
        if refit(days[i]) != last:
            last = refit(days[i]); cur = []
            base = np.isfinite(y) & (known <= i)
            for j in range(len(names)):
                r = base & np.isfinite(M[:, j]); xx = M[r, j]
                if r.sum() < min_rows or xx.std() == 0 or (xx != 0).sum() < 100: continue
                mu, sd = xx.mean(), xx.std(); xs = np.clip((xx - mu) / sd, -5, 5); yy = rank(y[r]) if ranked else np.clip(y[r], -5, 5)
                b, t = nw(xs, yy)
                if abs(t) > z: cur.append((j, mu, sd, b, t))
        for j, mu, sd, b, t in cur:
            act[i, j] = True
            if np.isfinite(M[i, j]): f[i] += b * np.clip((M[i, j] - mu) / sd, -5, 5) / len(cur)
    return names, act, f, cur
