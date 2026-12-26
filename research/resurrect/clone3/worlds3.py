"""Shadow Clone V3: four market generators, clue streams, execution. 5-day weeks for every market (Bitcoin's weekend is part of Monday). Calibrated on data before 2021 (calib.py)."""
import json, os, pickle, sys, numpy as np, pandas as pd
from numba import njit
HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.environ.get("E8_RAW", "/tmp/e8/raw"); END = pd.Timestamp("2025-07-01"); CUT = pd.Timestamp("2021-01-01"); PPY = 260; WK = 5; TMP = "/tmp/work/clone3"
def real():
    """Weekday log returns: BTC (network data price, 2013 on), GC and 19 futures without contract jumps (2001 on)."""
    f = f"{TMP}/real.pkl"
    if os.path.exists(f): return pd.read_pickle(f)
    sys.path.insert(0, os.path.join(HERE, "..", "..", "edge1", "inv3")); import data3 as d
    a = pd.read_csv(f"{RAW}/e1/inv1/cm.csv", usecols=["asset", "time", "PriceUSD"]); b = pd.Series(a.PriceUSD.values, pd.to_datetime(a.time.str[:10])).dropna(); b = b[b.index.dayofweek < 5]; o = {"BTC": np.log(b).diff()["2013":]}
    for m in ["GC"] + d.POOL: r = d.daily(m)["2001":].dropna(); o[m] = r[r.index.dayofweek < 5]
    o = pd.DataFrame(o); assert o.index.max() < END; o.to_pickle(f); return o
# ------------------------------------------------------------------ generators: all take z (drift added by clues, in units of daily volatility) and m (volatility multiplier from risk clues); return r, true volatility
@njit(cache=True)
def g_regime(P, mu, sd, z, m, U, E):
    """Three hidden states with their own drift and volatility (fitted by EM), fat-tailed noise."""
    n, T = z.shape; r = np.zeros((n, T)); s = np.zeros((n, T))
    for i in range(n):
        st = 0; c = 0.
        for t in range(T):
            u = U[i, t]; c = 0.; ns = 2
            for k in range(3):
                c += P[i, st, k]
                if u < c: ns = k; break
            st = ns; v = sd[i, st] * m[i, t]; s[i, t] = v; r[i, t] = mu[i, st] + v * (E[i, t] + z[i, t])
    return r, s
@njit(cache=True)
def g_sv(p, base, z, m, N1, N2, N3, U, E):
    """Two-speed random volatility, fat tails, jumps, slowly changing drift. p: a_slow, a_fast, leverage, jump rate, jump size, drift sharpe, drift spread, skew."""
    n, T = z.shape; r = np.zeros((n, T)); s = np.zeros((n, T))
    for i in range(n):
        a = p[i, 0] * N1[i, 0]; b = 0.; d = N3[i, 0]; q = p[i, 0] ** 2 / 2 + p[i, 1] ** 2 / 2
        for t in range(T):
            a = .994 * a + p[i, 0] * .1094 * N1[i, t]; b = .88 * b + p[i, 1] * .475 * N2[i, t] - p[i, 2] * (E[i, t - 1] if t else 0.); d = .992 * d + .1262 * N3[i, t]; v = base[i] * np.exp(a + b - q) * m[i, t]; x = E[i, t] + z[i, t] + (p[i, 5] + p[i, 6] * d) / 16.12
            if U[i, t] < p[i, 3]: x += p[i, 4] * (-1. if U[i, t] < p[i, 3] * p[i, 7] else 1.)
            s[i, t] = v; r[i, t] = v * x
    return r, s
@njit(cache=True)
def g_agents(p, base, z, m, N1, E):
    """Trend followers with capital that follows their own results, value buyers, noise with self-exciting activity, liquidity that dries up after big moves, forced selling. p: trend size, value pull, alpha, beta, liquidity loss, forced exit, drift, value noise."""
    n, T = z.shape; r = np.zeros((n, T)); s = np.zeros((n, T))
    for i in range(n):
        lp = np.zeros(T + 1); F = 0.; q = 0.; cap = 1.; h = 1.; w = 1.; stress = 0.
        for t in range(T):
            tgt = 0.
            for L in (21, 63, 126):
                k = max(t - L, 0); tgt += np.tanh((lp[t] - lp[k]) / (w * L ** .5)) / 3
            if t < 21: tgt = 0.
            if t and q * r[i, t - 1] / base[i] < -p[i, 5] * w: tgt *= .3                      # stopped out: everybody through the same door
            dq = .25 * (tgt - q); liq = 1. + p[i, 4] * stress; v = h ** .5 * liq * m[i, t]
            dF = p[i, 6] / 16.12 + p[i, 7] * N1[i, t] + z[i, t] * v; F += dF; gap = F - lp[t]; pull = p[i, 1] * gap * min(1., abs(gap) / 15.)
            x = v * E[i, t] + z[i, t] * v + p[i, 6] / 16.12 + p[i, 0] * cap * dq * liq + pull; x = min(max(x, -14.), 14.)
            cap = min(max(cap * (1 + .02 * q * x / w) * .999 + .001, .3), 3.); q += dq; lp[t + 1] = lp[t] + x; w = (.97 * w * w + .03 * x * x) ** .5; stress = .9 * stress + .1 * min(max(abs(x) / w - 1.5, 0.), 4.)
            h = (1 - p[i, 2] - p[i, 3]) + p[i, 2] * min(x * x, 60.) + p[i, 3] * h; s[i, t] = v * base[i]; r[i, t] = x * base[i]
    return r, s
def g_block(X, z, m, g, dep, L=60, sd=None):
    """Blocks of real days before 2021 (random length, mean L), the same days for all markets when dep, so clustering inside blocks and links between markets survive."""
    n, T = z.shape; N = X.shape[1]; o = np.empty((n, T)); v = np.empty((n, T))
    for i in range(n):
        if i == 0 or not dep: new = g.random(T) < 1 / L; new[0] = True; st = g.integers(0, N, T)[np.maximum.accumulate(np.where(new, np.arange(T), 0))]; ix = (st + np.arange(T) - np.maximum.accumulate(np.where(new, np.arange(T), 0))) % N
        o[i] = X[i, ix]; v[i] = sd[i, ix]
    return o * m + z * v * m, v * m
def params():
    return pickle.load(open(f"{HERE}/out/calib.pkl", "rb"))
def markets(P, n, g):
    """Asset mix: Bitcoin, gold, then futures, for one or a few markets a random draw."""
    a = P["names"]; f = [a[k] for k in 2 + g.permutation(len(a) - 2)]; 
    return ([["BTC", "GC"][g.integers(2)] if g.random() < .5 else f[0]] if n == 1 else (["BTC", "GC"] + f)[:n])
def prices(gen, P, names, z, m, g, dep=True):
    n, T = z.shape; k = [P["names"].index(a) for a in names]; t = lambda nu: np.clip(g.standard_t(nu, (n, T)) / (nu / (nu - 2)) ** .5, -9, 9); N = lambda: g.standard_normal((n, T))
    E = t(5)
    if dep and n > 1: c = .45; E = c * t(5)[:1] * P["sign"][k][:, None] + (1 - c * c) ** .5 * E
    if gen == "block": return g_block(P["X"][k], z, m, g, dep, sd=P["S"][k])
    if gen == "regime": h = P["hmm"]; return g_regime(h["P"][k], h["mu"][k], h["sd"][k], z, m, g.random((n, T)), E)
    ty = np.array([0 if a == "BTC" else 1 if a == "GC" else 2 for a in names]); b = P["sd"][k]
    if gen == "sv": return g_sv(P["sv"][ty], b, z, m, N(), N(), N(), g.random((n, T)), E)
    return g_agents(P["agents"][ty], b, z, m, N(), E)
GENS = ["block", "regime", "sv", "agents"]
# ------------------------------------------------------------------ execution
@njit(cache=True)
def execute(w, r, sv, norm, cost, U1, U2, U3, U4, real_world):
    """w (n, W): target weight set at the close of week w's last day, earning from the next day. Daily fills with delay, misses, partial fills (worse when the price runs away), costs that rise with volatility, outages. Returns weekly pnl after cost, cost, turnover per market."""
    n, W = w.shape; O = np.zeros((n, W)); C = np.zeros((n, W)); Q = np.zeros((n, W))
    for i in range(n):
        h = 0.; out = 0
        for k in range(W):
            for j in range(5):
                t = 5 * k + j; q = w[i, k] - h; hot = sv[i, t] / norm[i]
                if real_world:
                    if U1[i, t] < .001 * (1 + 4 * (hot > 2)): out = 1 + int(U2[i, t] * 3)
                    if out > 0: out -= 1; q = 0.
                    elif U3[i, t] < .05: q = 0.                                               # late or missed
                    elif U4[i, t] < .25: q *= .5 if q * r[i, t] > 0 else 1.                    # price runs away: half filled
                if abs(q) > 1e-9: c = abs(q) * cost[i] * (max(.5, hot) ** 1.0 if real_world else 1.) + (abs(q) * .02 * sv[i, t] if real_world else 0.); h += q; C[i, k] += c; Q[i, k] += abs(q)
                O[i, k] += h * r[i, t]
            O[i, k] -= C[i, k]
    return O, C, Q
# ------------------------------------------------------------------ clue streams, weekly
KIND = ["real", "temporary", "dying", "regime", "flip", "copy_real", "risk", "echo", "noise", "copy_noise"]
@njit(cache=True)
def _ar(E, phi):
    for t in range(1, E.shape[-1]): E[..., t] = phi * E[..., t - 1] + (1 - phi * phi) ** .5 * E[..., t]
    return E
def world(gen, P, n, W, seed, spec, dep=True, start=52, names=None, xcorr=None, spread=.6):
    """spec: list of (kind, strength). spread: a clue works between (1-spread) and (1+spread) times as well from one market to the next. strength = correlation of the clue with next week's result (volatility units). Clues start in week 0; the learner may use data from `start` on (one year before it only feeds trends).
    Returns weekly arrays: X (J, n, W) known at the end of week w; y next week's log return over known volatility; m1 m3 m12; live true strength (J, W)."""
    g = np.random.default_rng([seed, GENS.index(gen)]); J = len(spec); T = 5 * W; X = np.empty((J, n, W)); live = np.zeros((J, W)); names = names or markets(P, n, g); xc = g.choice([0., .5]) if xcorr is None else xcorr
    reg = np.empty(W); q = 0
    for w in range(W): q = 1 - q if g.random() < 1 / 40 else q; reg[w] = q
    last_noise = None
    for j, (kind, k) in enumerate(spec):
        phi = g.choice([.5, .8, .93]); e = g.standard_normal((n, W)); X[j] = _ar(xc ** .5 * g.standard_normal((1, W)) + (1 - xc) ** .5 * e, phi); L = np.zeros(W)
        if kind == "real": L[:] = k
        if kind == "temporary": a = g.integers(start, W - 104); L[a:a + g.integers(78, 208)] = k
        if kind in ("dying", "flip"): d = g.integers(start + 104, W - 104); L[:d] = k; L[d:] = 0 if kind == "dying" else -k
        if kind == "regime": L = k * reg * 1.0
        live[j] = L
        if kind == "copy_real": X[j] = .85 * X[0] + .527 * _ar(g.standard_normal((n, W)), .5)
        if kind == "copy_noise" and last_noise is not None: X[j] = .85 * X[last_noise] + .527 * X[j]
        if kind == "noise": last_noise = j
    het = g.uniform(1 - spread, 1 + spread, (J, n)); D = sum(live[j][None] * X[j] * het[j][:, None] for j in range(J)) / 5 ** .5 if J else np.zeros((n, W)); rk = [j for j in range(J) if spec[j][0] == "risk"]; V = np.exp(sum(np.clip(.30 * X[j], -.9, .9) for j in rk) - .045 * len(rk)) if rk else np.ones((n, W)); V = V * (1 + .25 * reg)[None]
    lag = lambda a, f: np.repeat(np.c_[np.full((n, 1), f), a[:, :-1]], 5, 1); r, s = prices(gen, P, names, lag(D, 0.), lag(V, 1.), g, dep)            # week w's clue moves the days of week w+1
    r = np.clip(r, -.6, .6); o = weekly(r); 
    for j in range(J):
        if spec[j][0] == "echo": X[j] = .75 * np.clip(o["wk"], -3, 3) + .66 * X[j]                                       # tells what the price already did
    pi = g.permutation(J); return o | dict(X=X[pi], live=live[pi], kind=[spec[i][0] for i in pi], k=np.array([spec[i][1] for i in pi], float), r=r, s=s, names=names, norm=P["sd"][[P["names"].index(a) for a in names]], cost=np.array([.001 if a == "BTC" else .0005 if a == "GC" else .0004 for a in names]), U=g.random((4, n, T), dtype=np.float32).astype(float))
@njit(cache=True)
def _ew(r, lam, s0):
    n, T = r.shape; o = np.empty((n, T))
    for i in range(n):
        v = s0[i]
        for t in range(T): v = lam * v + (1 - lam) * r[i, t] ** 2; o[i, t] = v ** .5
    return o
def weekly(r):
    """Weekly facts from daily log returns, all known at the end of week w; y belongs to week w+1."""
    n, T = r.shape; W = T // 5; l = np.c_[np.zeros((n, 1)), np.cumsum(r, 1)]; v = _ew(r, .97, (r[:, :60] ** 2).mean(1)); e = 5 * np.arange(1, W + 1); f = lambda k: (l[:, e] - l[:, np.maximum(e - k, 0)]) / (v[:, e - 1] * k ** .5); vw = v[:, e - 1] * 5 ** .5; nx = np.c_[l[:, e[1:]] - l[:, e[:-1]], np.zeros((n, 1))]; rv = np.sqrt((r.reshape(n, W, 5) ** 2).mean(2)); nrv = np.c_[rv[:, 1:], rv[:, -1:]]
    return dict(y=np.clip(nx / vw, -5, 5), C=np.stack([f(21), f(63), f(252)]), wk=f(5), v=v[:, e - 1], yv=np.log(np.maximum(nrv, 1e-5) / v[:, e - 1]), l=l)
