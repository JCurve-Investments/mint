"""Audit shared parts: the real Bitcoin holdings (four books), the gold book, a fast simulator for changes, trades, noise. Inputs written by prep.py."""
import os, sys, json
import numpy as np, pandas as pd
from numba import njit
from scipy import stats as st
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import common as C
W = "/tmp/work/audit"; Q = pd.read_parquet(f"{W}/btc6.parquet"); S0 = pd.Timestamp("2015-07-20"); YR = 365
BEST = C.best()[S0:]; DAYS = BEST.index; T = len(DAYS)
H = Q[["h0", "h6", "h12", "h18"]].values.copy(); ON = Q[["on0", "on6", "on12", "on18"]].values > 0; P = Q.p.values; TI = Q.index; R6 = np.r_[0, P[1:] / P[:-1] - 1]
DI = ((TI - pd.Timedelta(seconds=1)).normalize() - S0).days.values                # day each 6-hour return belongs to (negative = before the start)
MID = np.flatnonzero(TI.hour == 0); d_ = P[MID]; rd = np.r_[0, d_[1:] / d_[:-1] - 1]; V = np.sqrt(pd.Series(rd ** 2).ewm(alpha=.06, min_periods=30).mean().values); V = np.where(np.isfinite(V), V, .04) + 1e-9
DAYOF = np.maximum(np.searchsorted(MID, np.arange(len(P)), "right") - 1, 0)        # latest midnight at or before each step
SIZE = np.minimum(.4 / (V * 365 ** .5), .85)


@njit(cache=True)
def book(target, base, r, di, n, cost, band, lag, fin):
    """Daily money of holdings that follow `target` (steps x books) with a dead band; always refreshed when the base book trades."""
    o = np.zeros(n); N, K = target.shape
    for b in range(K):
        h = 0.; h1 = 0.; h2 = 0.
        for i in range(N):
            held = h if lag == 1 else h1                                           # holding that earns r[i]
            x = held * r[i] - abs(held) * fin
            h1 = h
            w = max(min(target[i, b], .85), -.85)
            if abs(w - h) > band or (i > 0 and base[i, b] != base[i - 1, b]) or (w == 0. and h != 0.): x -= cost * abs(w - h); h = w
            if di[i] >= 0 and di[i] < n: o[di[i]] += x / K
    return o


class World:
    """scope 'acct': points of the whole account (half Bitcoin, half carry, half gold). 'btc18': the Bitcoin book alone, 2018 on. 'gold': GLD book alone, 2005 on."""
    def __init__(s, scope):
        s.scope = scope; s.lag, s.cost, s.ppy, s.fin = 1, .001, 365, .03 / 1460; s.h, s.r, s.di, s.n = H, R6, DI, T; s.dayof, s.v, s.size, s.px, s.on = DAYOF, V, SIZE, d_, ON
        if scope == "acct": s.b0 = BEST.best.values; s.wt = .5; s.k = slice(0, T)
        elif scope == "acct21": s.b0 = BEST.best.values; s.wt = .5; s.k = slice((pd.Timestamp("2021-01-01") - S0).days, (pd.Timestamp("2025-06-01") - S0).days)
        elif scope == "btc18": s.b0 = BEST.btc.values; s.wt = 1.; s.k = slice((pd.Timestamp("2018-01-01") - S0).days, T)
        else:
            g = pd.read_parquet(f"{W}/gld.parquet"); s.px = g.p.values; s.r = np.r_[0, s.px[1:] / s.px[:-1] - 1]; s.h = g.h.values[:, None].copy(); s.n = len(g); s.di = np.arange(s.n); s.dayof = np.arange(s.n); s.lag, s.cost, s.ppy, s.fin = 2, .0005, 252, 0.; s.b0 = g.r.values; s.wt = 1.; s.k = slice(int(np.searchsorted(g.index, pd.Timestamp("2005-10-01"))), s.n); s.v = np.sqrt(pd.Series(s.r ** 2).ewm(alpha=.06, min_periods=30).mean().values); s.v = np.where(np.isfinite(s.v), s.v, .01) + 1e-9; s.size = np.minimum(.12 / (s.v * 252 ** .5), .85); s.on = s.h > 0
        s.plain = book(s.h, s.h, s.r, s.di, s.n, s.cost, .1, s.lag, s.fin); s.base = s.b0[s.k]; s.sd = s.base.std()
    def run(s, target, band=.1): return s.b0 + s.wt * (book(np.ascontiguousarray(target), s.h, s.r, s.di, s.n, s.cost, band, s.lag, s.fin) - s.plain)
    def gain(s, x): x = x[s.k]; return 100 * s.ppy * float(x.mean() * s.sd / x.std() - s.base.mean()) if x.std() > 0 else -100 * s.ppy * s.base.mean()
    def mult(s, m, band=.1): return s.run(s.h * m[s.dayof][:, None], band)          # multiplier by day
    def own(s, x, band=.1): return s.run(s.h + (s.size * x)[s.dayof][:, None], band)  # own position by day
    def ahead(s, n):
        """Return over the next n days in volatility units, from the first price at which a decision of day t can be filled."""
        l = np.log(s.px); y = np.full(len(l), np.nan); a = s.lag - 1; y[:len(l) - n - a] = l[n + a:] - l[a:len(l) - n]; return y / (s.v * n ** .5)
    def in_window(s):
        if s.scope == "gold": return np.arange(s.n) >= s.k.start
        q = np.arange(len(s.px)); f = lambda k: np.searchsorted(TI[MID], S0 + pd.Timedelta(days=k)); return (q >= f(s.k.start)) & (q < f(s.k.stop))


def spells(on):
    d = np.diff(np.r_[0, on.astype(int), 0]); return np.flatnonzero(d == 1), np.flatnonzero(d == -1) - 1
class Trades:
    """Bitcoin trades of the four books grouped: trades of different books that overlap most share one number (they are the same decision). idx: number by step and book."""
    def __init__(s, w):
        s.w = w; s.idx = np.full(w.h.shape, -1); G = []; px = P if w.scope != "gold" else w.px; vol = w.v[w.dayof]; res = {}
        for b in range(w.h.shape[1]):
            for a, z in zip(*spells(w.on[:, b])):
                z1 = min(z + 1, len(px) - 1); k, o = -1, 0
                for j, (ga, gz) in enumerate(G):
                    q = min(z, gz) - max(a, ga) + 1
                    if q > o: k, o = j, q
                if k < 0 or b == 0: G.append([a, z]); k = len(G) - 1
                s.idx[a:z + 1, b] = k; res.setdefault(k, []).append((np.log(px[z1] / px[a]), np.log(px[z1] / px[a]) / vol[a]))
        s.res = np.array([np.mean([q[0] for q in res[k]]) for k in range(len(G))]); s.y = np.array([np.mean([q[1] for q in res[k]]) for k in range(len(G))]); s.start = np.array([g[0] for g in G]); s.end = np.array([g[1] for g in G])
        s.use = (w.di[s.end] >= (w.k.start or 0)) & (w.di[s.start] < w.k.stop); s.n = int(s.use.sum())
        s.money = np.array([(w.h * np.where(s.idx == k, 1, 0) / w.h.shape[1])[:-1].sum(1) @ w.r[1:] if s.use[k] else 0. for k in range(len(G))])
    def run(s, m): t = np.where(s.idx >= 0, s.w.h * np.r_[m, 1.][s.idx], s.w.h); return s.w.run(t)


def nrank(y): k = np.isfinite(y); o = np.zeros(len(y)); o[k] = st.norm.ppf((st.rankdata(y[k]) - .5) / k.sum()); return o
def sticky(g, n, w): e = np.cumsum(np.r_[0, g.standard_normal(n + w)]); return (e[w:n + w] - e[:n]) / w ** .5
def ar(g, n, tau): from scipy.signal import lfilter; a = np.exp(-1 / tau); return lfilter([(1 - a * a) ** .5], [1, -a], g.standard_normal(n + 500))[500:]
def dprime(auc): return 2 ** .5 * st.norm.ppf(auc)
_blocks = {}
def fast_se(base, new, ppy, B=2000, L=91, seed=1, full=False):
    """common.gain's error with 2,000 resamples (same formula)."""
    n = len(base)
    if n not in _blocks: _blocks[n] = np.random.default_rng(seed).integers(0, n - L + 1, (B, n // L))
    a = _blocks[n]; k = a.shape[1] * L; q = lambda x: (lambda c: (c[a + L] - c[a]).sum(1) / k)(np.r_[0, np.cumsum(x)]); x, y = base, new; mx, xx, my, yy = q(x), q(x * x), q(y), q(y * y); g = 100 * ppy * (my / np.sqrt(yy - my * my) * np.sqrt(xx - mx * mx) - mx); v = 100 * ppy * (y.mean() / y.std() * x.std() - x.mean()); return (float(v), float(g.std()), float((g - g.mean() >= v).mean()))
