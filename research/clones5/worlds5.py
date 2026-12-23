"""CLONE-5 simulated worlds. One world = six years of days; see PREREG_CLONE5.md."""
import numpy as np
from numba import njit
T = 6 * 365; SCORE = 2 * 365
KINDS = {"news": ["news real", "news misleading", "news priced in", "relation vanishes", "nothing"], "combined": ["signals reinforce", "signals contradict", "relation vanishes", "nothing"], "vol": ["volatility known", "nothing"], "dips": ["dips rebound", "dips continue", "relation vanishes", "nothing"]}
@njit(cache=True)
def _prices(e, u, jump, switch, state0, k, pred, dipk, end, end_sign, seed_v):
    """Returns r and true daily volatility. pred[i, t]: known at the close of t, moves days t+1. dipk: extra drift in volatility units on the 5 days after a dip sign."""
    n, T = e.shape; r = np.zeros((n, T)); s = np.zeros((n, T)); mu = np.array([.0075, -.0045, .0005]); dur = 1 / 130.
    for i in range(n):
        st = state0[i]; lv = 0.; lp = np.zeros(T + 1); left = 0
        for t in range(T):
            if u[i, t] < dur: st = (st + (1 if switch[i, t] < .5 else 2)) % 3
            lv = .97 * lv + .12 * seed_v[i, t]; v = .026 * np.exp(lv) * (1.25 if st == 1 else 1.); on = 1. if t < end[i] else end_sign[i]
            x = mu[st] + v * e[i, t]
            if jump[i, t] < .0025: x -= 3.5 * v
            if t > 0: x += on * k[i] * pred[i, t - 1] * v
            if left > 0: x += on * dipk[i] * v; left -= 1
            x = min(max(x, -.45), .45); r[i, t] = x; s[i, t] = v; lp[t + 1] = lp[t] + np.log1p(x)
            if t >= 205 and lp[t + 1] - lp[t - 4] < -v * 5 ** .5 and lp[t + 1] > lp[t + 1 - 200:t + 2].mean(): left = 5
    return r, s
def ar(g, shape, phi):
    e = g.standard_normal(shape).astype(np.float32); o = np.empty_like(e); o[..., 0] = e[..., 0]; c = (1 - phi * phi) ** .5
    for t in range(1, shape[-1]): o[..., t] = phi * o[..., t - 1] + c * e[..., t]
    return o
def world(kind, n, seed):
    """dict: r (n, T); s true volatility; X (n, signals, T) known at the close of t; iv forecast of tomorrow's volatility; k strength."""
    g = np.random.default_rng([seed, sum(map(ord, kind))]); e = np.clip(g.standard_t(4, (n, T)) / 2 ** .5, -8, 8); k = np.zeros(n); dk = np.zeros(n); end = np.full(n, T); es = np.zeros(n); fam = "nothing"
    if kind in ("news real", "news misleading"): k = g.uniform(.02, .10, n) * (1 if kind == "news real" else -1)
    if kind.startswith("signals"): k = g.uniform(.02, .10, n)
    if kind in ("dips rebound", "dips continue"): dk = g.uniform(.1, .4, n) * (1 if kind == "dips rebound" else -1)
    if kind.startswith("relation vanishes"): k = g.uniform(.05, .10, n); dk = g.uniform(.2, .4, n); end = g.integers(SCORE, T - 365, n); es = np.where(g.random(n) < .5, 0., -1.)
    if kind.startswith("signals") or kind == "relation vanishes:combined":
        X = ar(g, (n, 6, T), .8); w = np.ones(6); w[3:] = -1 if kind == "signals contradict" else 1; h = (X * w[None, :, None]).sum(1) / 6 ** .5
    else:
        h = ar(g, (n, T), .7); q = np.array([.8, .6, .4, .2, 0.]); X = np.stack([a * h + (1 - a * a) ** .5 * ar(g, (n, T), .5) for a in q], 1)
    r, s = _prices(e, g.random((n, T)), g.random((n, T)), g.random((n, T)), g.integers(0, 3, n), k, h.astype(np.float64), dk, end, es, g.standard_normal((n, T)))
    if not kind.startswith("signals") and not kind.endswith("combined"):       # outlets also echo the day's move, as real news does
        z = np.clip(r / s, -4, 4)[:, None, :]; b = .7 if kind == "news priced in" else .3; X = (X + b * z) / (1 + b * b) ** .5
    fut = np.c_[s[:, 1:], s[:, -1:]]; iv = fut * np.exp(.12 * g.standard_normal((n, T))) if kind == "volatility known" else None; return dict(r=r, s=s, X=X.astype(np.float64), iv=iv, k=k, dk=dk, end=end)
