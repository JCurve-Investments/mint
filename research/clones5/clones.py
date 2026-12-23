"""CLONE-5: the clones. All work on daily arrays (worlds, days) and use only what is known at the close of day t; positions earn from day t+1."""
import numpy as np
from numba import njit
A = 365 ** .5
@njit(cache=True)
def ew(x, lam):
    o = np.empty_like(x)
    for i in range(x.shape[0]):
        m = np.nan
        for t in range(x.shape[1]):
            v = x[i, t]
            if np.isfinite(v): m = v if not np.isfinite(m) else lam * m + (1 - lam) * v
            o[i, t] = m
    return o
def vol(r): return np.sqrt(ew(r ** 2, .94))
def trend(r, n=30):
    """1 when the price is above its level n days ago."""
    l = np.cumsum(np.log1p(r), 1); o = np.zeros_like(l); o[:, n:] = l[:, n:] > l[:, :-n]; return o
@njit(cache=True)
def book(r, on, size, m, cap, cost, carry):
    """Target = trend x size x m, capped. Trades on a gap above 0.2, on entry, on exit and when m changes by 0.1 or more."""
    n, T = r.shape; o = np.zeros((n, T)); W = np.zeros((n, T))
    for i in range(n):
        h = 0.; pm = 1.; was = 0.
        for t in range(T):
            o[i, t] += h * (r[i, t] - carry); w = min(on[i, t] * size[i, t] * m[i, t], cap)
            if abs(w - h) > .2 or on[i, t] != was or (on[i, t] > 0 and abs(m[i, t] - pm) >= .1): o[i, t] -= cost * abs(w - h); h = w; pm = m[i, t]
            was = on[i, t]; W[i, t] = h
    return o, W
@njit(cache=True)
def twin(r, on, size, m, cap, cost, carry):
    """Clue-free twin of book: trades on the same days as the clone with multiplier m, but at the plain size."""
    n, T = r.shape; o = np.zeros((n, T))
    for i in range(n):
        h = 0.; q = 0.; pm = 1.; was = 0.
        for t in range(T):
            o[i, t] += q * (r[i, t] - carry); w = min(on[i, t] * size[i, t] * m[i, t], cap); u = min(on[i, t] * size[i, t], cap)
            if abs(w - h) > .2 or on[i, t] != was or (on[i, t] > 0 and abs(m[i, t] - pm) >= .1): o[i, t] -= cost * abs(u - q); q = u; h = w; pm = m[i, t]
            was = on[i, t]
    return o
def bench(r, m=None, size=None, on=None, target=.4, cost=.001, carry=.03 / 365, cap=.85):
    on = trend(r) if on is None else on; size = np.minimum(target / (vol(r) * A + 1e-9), 1.) if size is None else size; m = np.ones_like(r) if m is None else m; return book(r, on.astype(float), np.nan_to_num(size), m.astype(float), cap, cost, carry)
def z(x, lam=.98):
    """Against its own past: exponentially weighted mean and spread, yesterday's values."""
    m = ew(x, lam); s = np.sqrt(ew((x - m) ** 2, lam)); lag = lambda q: np.c_[np.full((len(q), 1), np.nan), q[:, :-1]]; return np.nan_to_num(np.clip((x - lag(m)) / (lag(s) + 1e-9), -3, 3))
def outcome(r, v, H=5):
    """Result of days t-H+1..t in volatility units: known at t, belongs to the clue of day t-H."""
    l = np.cumsum(np.log1p(r), 1); y = np.zeros_like(l); y[:, H:] = (l[:, H:] - l[:, :-H]) / (v[:, :-H] * H ** .5 + 1e-9); return np.clip(y, -4, 4)
def record(x, r, v, on=None, H=5, life=365):
    """Past link of clue x with what followed, and its t value, by day. Uses finished outcomes only."""
    y = outcome(r, v, H); w = np.ones_like(r) if on is None else on; lx = np.zeros_like(x); lx[:, H:] = x[:, :-H]; lw = np.zeros_like(x); lw[:, H:] = w[:, :-H]; lam = .5 ** (1 / life); my = ew(np.where(lw > 0, y, np.nan), lam); p = lx * (y - np.nan_to_num(my)) * lw
    c, vx, n = acc(p, lam), acc(lx * lx * lw, lam), acc(lw, lam); s2 = acc(p * p, lam); b = c / (vx + 1e-9); t = c / np.sqrt(s2 * H + 1e-9); return np.where(n > 60, b, 0.), np.where(n > 60, t, 0.)
@njit(cache=True)
def acc(x, lam):
    o = np.empty_like(x)
    for i in range(x.shape[0]):
        m = 0.
        for t in range(x.shape[1]): m = lam * m + x[i, t]; o[i, t] = m
    return o
step = lambda s, th=.5, k=.25: 1 + k * (s > th) - k * (s < -th)
tilt = lambda s, k=.25: np.clip(1 + np.round(k * np.clip(s, -2, 2) * 10) / 10, .5, 1.5)
def past_ret(r, n): l = np.cumsum(np.log1p(r), 1); o = np.zeros_like(l); o[:, n:] = l[:, n:] - l[:, :-n]; return o
def surprise(x, r, v):
    """Part of x not explained by the last 1 and 7 days' moves (explained part learned from the past)."""
    a = np.clip(r / (v + 1e-9), -4, 4); b = np.clip(past_ret(r, 7) / (v * 7 ** .5 + 1e-9), -4, 4); o = x.copy()
    for q in (a, b): c = np.nan_to_num(ew(o * q, .99) / (ew(q * q, .99) + 1e-9)); c = np.c_[np.zeros((len(c), 1)), c[:, :-1]]; o = o - c * q
    return o
def trust(x, r, v, life=365):
    """Round 2. Round 1's significance test used overlapping 5-day outcomes and was more than twice too strict, so the gates almost never opened. This one uses next-day outcomes and grows smoothly: 0 with no record, 1 (or -1) at t = 3."""
    return np.clip(record(x, r, v, H=1, life=life)[1] / 3, -1, 1)
def drawstop(r, on, size, m, days=90):
    """1 while the tilt's own last `days` days did not lose money."""
    e = (m - 1) * on * size; g = np.zeros_like(r); g[:, 1:] = e[:, :-1] * r[:, 1:]; c = np.cumsum(g, 1); d = c.copy(); d[:, days:] = c[:, days:] - c[:, :-days]; return d >= 0
# ---------------------------------------------------------- families: name -> (r, X, extras) -> multiplier
def news(name, r, X, on, size):
    v = vol(r); a = z(X.mean(1)); k = lambda s, t: np.where(np.abs(t) > 2, np.sign(t), 0.) * s
    if name == "N0": return step(a)
    if name == "N1": return step(z(surprise(X.mean(1), r, v)))
    if name in ("N2", "N8"):
        Z = np.stack([z(X[:, j]) for j in range(X.shape[1])], 1); w = np.stack([np.maximum(record(Z[:, j], r, v)[1], 0) for j in range(Z.shape[1])], 1); s = (w * Z).sum(1) / (np.sqrt((w ** 2).sum(1)) + 1e-9)
        if name == "N2": return step(s)
        w = np.stack([np.maximum(trust(Z[:, j], r, v), 0) for j in range(Z.shape[1])], 1); s = (w * Z).sum(1) / (np.sqrt((w ** 2).sum(1)) + .3); return tilt(s * np.maximum(trust(s, r, v), 0))
    if name == "N9": return tilt(1.5 * a * trust(a, r, v))
    if name == "N10": Z = np.stack([z(X[:, j]) for j in range(X.shape[1])], 1); q = Z.mean(1) / (Z.std(1) + .3); return tilt(1.5 * q * trust(q, r, v))
    if name == "N3": return step(z(ew(X.mean(1), .9)))
    if name == "N4": l = np.c_[np.zeros((len(a), 1)), a[:, :-1]]; return step(np.where(np.sign(r) == np.sign(l), l, 0.))
    if name == "N5": Z = np.stack([z(X[:, j]) for j in range(X.shape[1])], 1); return tilt(Z.mean(1) / (Z.std(1) + .3))
    if name == "N6": return tilt(k(a, record(a, r, v)[1]))
    if name == "N7": m = tilt(k(a, record(a, r, v)[1])); return np.where(drawstop(r, on, size, m), m, 1.)
@njit(cache=True)
def ridge(X, y, on, life, pen, to_equal, every=30, H=5):
    """Refit every 30 days on finished outcomes, exponentially forgetting. Returns forecast and its standard error."""
    n, J, T = X.shape; F = np.zeros((n, T)); S = np.ones((n, T)); lam = .5 ** (1 / life); I = np.eye(J)
    for i in range(n):
        G = np.zeros((J, J)); c = np.zeros(J); yy = 0.; N = 0.; b = np.zeros(J); V = np.eye(J); ready = False
        for t in range(T):
            G *= lam; c *= lam; yy *= lam; N *= lam
            if t >= H and on[i, t - H] > 0:
                x = X[i, :, t - H].copy(); G += np.outer(x, x); c += x * y[i, t]; yy += y[i, t] ** 2; N += 1
            if t % every == 0 and N > 120:
                M = np.linalg.inv(G + pen * N * I); prior = np.ones(J) * max(c.sum(), 0.) / (np.trace(G) + 1e-9); b = M @ (c + pen * N * prior * to_equal); V = M * (yy / N) * H; ready = True
            if ready: x = X[i, :, t].copy(); F[i, t] = x @ b; S[i, t] = np.sqrt(max(x @ V @ x, 1e-9))
    return F, S
def combined(name, r, X, on, size):
    v = vol(r); y = outcome(r, v); Z = np.stack([z(X[:, j]) for j in range(X.shape[1])], 1); J = Z.shape[1]; every = np.ones_like(r)
    if name == "C0": f, _ = ridge(Z, y, every, 730, .2, 0.); return tilt(z(f), .25)
    if name == "C1": return tilt(z(Z.sum(1)))
    if name == "C2": f, _ = ridge(Z, y, every, 730, 1., 1.); return tilt(z(f), .25)
    T_ = np.stack([record(Z[:, j], r, v, life=730)[1] for j in range(J)], 1)
    if name in ("C3", "C6"): s = (np.where(np.abs(T_) > 2, np.sign(T_), 0.) * Z).sum(1) / J ** .5; m = tilt(s); return np.minimum(m, 1.) if name == "C6" else m
    if name == "C4":
        f, s = ridge(Z, y, every, 730, .2, 0.); m = tilt(np.where(np.abs(f) > s, f / s - np.sign(f), 0.), .25)
        return m
    if name in ("C8", "C9"):
        q = np.stack([trust(Z[:, j], r, v, 730) for j in range(J)], 1); s = (q * Z).sum(1) / np.sqrt(J)
        return tilt(1.5 * s) if name == "C8" else tilt(1.5 * z((q * Z).sum(1)) * np.maximum(trust((q * Z).sum(1), r, v, 730), 0))
    if name == "C5":
        e = np.stack([.25 * np.clip(Z[:, j], -2, 2) * q for j in range(J) for q in (1, -1)], 1); g = np.zeros_like(e); g[:, :, 1:] = e[:, :, :-1] * (r / (v + 1e-9))[:, None, 1:]; c = np.cumsum(g, 2); w = np.exp(np.clip(.15 * c, -30, 30)); return np.clip(1 + np.round((w * e).sum(1) / (w.sum(1) + 2 * J) * 10) / 10, .5, 1.5)
def volsize(name, r, iv, on, target=.4):
    v = vol(r); f = np.where(np.isfinite(iv), iv, v); s = lambda q: np.minimum(target / (q * A + 1e-9), 1.)
    if name == "V0": return s(v)
    if name == "V1": return s(f)
    if name == "V2": return s(ew(f, .8))
    if name == "V3": return s(v) * np.where(f > 1.5 * v, .5, 1.)
    if name == "V4": return s(np.sqrt((v ** 2 + f ** 2) / 2))
    if name == "V5": q = np.abs(past_ret(r, 30)) / (f * 30 ** .5 + 1e-9); return s(f) * np.clip(q / 1.0, .5, 1.5)
    if name == "V8": q = np.abs(past_ret(r, 30)) / (v * 30 ** .5 + 1e-9); return s(v) * np.clip(q, .5, 1.5)                    # V5 without the option forecast: which half does the work?
    if name == "V6": h = np.clip(ew(f ** 2, .98) ** .5 / (ew(v ** 2, .98) ** .5 + 1e-9), .5, 2); return s(np.sqrt((v ** 2 + (f / h) ** 2) / 2))         # forecast freed of its usual premium
    if name == "V9": h = np.clip(ew(f ** 2, .98) ** .5 / (ew(v ** 2, .98) ** .5 + 1e-9), .5, 2); g = np.sqrt((v ** 2 + (f / h) ** 2) / 2); return s(g) * np.clip(np.abs(past_ret(r, 30)) / (g * 30 ** .5 + 1e-9), .5, 1.5)
@njit(cache=True)
def dipbook(r, ro, rs, name, cost, tb):
    """r: close-to-close; ro: overnight part, rs: session part (r = both). Signal at the close, traded at the next open. Returns daily result above T-bills, position."""
    n, T = r.shape; o = np.zeros((n, T)); W = np.zeros((n, T))
    for i in range(n):
        lp = np.zeros(T + 1); h = 0.; want = 0.; left = 0; low = 0.; e2 = 0.; n2 = 0; wait = 0; m2 = 0.; paid = np.zeros(4000); np_ = 0; tr = 0.; inn = False; short = 0.
        for t in range(T):
            o[i, t] = h * ro[i, t] - cost * abs(want - h) + want * rs[i, t] - want * tb; tr += h * ro[i, t] + want * rs[i, t]; h = want; lp[t + 1] = lp[t] + np.log1p(r[i, t]); W[i, t] = h
            a = max(0, t - 59); k = t + 1 - a
            if t < 205: continue
            d = lp[a + 1:t + 2] - lp[a:t + 1]; s = d.std() * (k / (k - 1)) ** .5; f = (lp[t + 1] - lp[t - 4]) / (s * 5 ** .5 + 1e-12); up = lp[t + 1] > np.log(np.exp(lp[t + 1 - 199:t + 2] - lp[t + 1]).mean()) + lp[t + 1]; g = up and f < -1
            if name == 6 or name == 9: g = g and d[-10:].std() > 1.2 * s
            if name == 1 or name == 8:
                if g: wait = 5
                g = wait > 0 and d[-1] > 0; wait -= 1
                if g: wait = 0
            if g:
                if left <= 0: low = lp[t + 1]; tr = 0.; inn = True
                left = 5
            elif left <= 0 and inn: paid[np_ % 4000] = tr; np_ += 1; inn = False
            ok = left > 0; amt = 1.
            if name == 2 and ok and lp[t + 1] > lp[t - 3:t + 2].mean() and not g: ok = False; left = 0
            if (name == 3 or name == 9) and ok and lp[t + 1] < low - s * 5 ** .5: ok = False; left = 0
            if name == 4: amt = min(max(-f, 1.), 2.) / 1.5 if g else (want if want > 0 else 1.)
            if name == 5 and np_ >= 20 and paid[max(0, np_ - 20):np_].mean() <= 0: amt = 0.
            if name == 7 or name == 8:                                           # round 2: gate on significance over a longer record, and size by it
                if np_ >= 20: q = paid[max(0, np_ - 60):np_]; tt = q.mean() / (q.std() / len(q) ** .5 + 1e-9); amt = min(max(tt / 2, 0.), 1.)
                else: amt = .5
            want = amt if ok else 0.; left -= 1
    return o, W
