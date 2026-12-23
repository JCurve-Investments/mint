"""The futures the clones practise in, built on SIM-1's resampled weeks (../sim/fast.py). See PREREG_CLONE1.md."""
import os, sys, math, datetime as dt
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sim"))
import fast as F, sim
W0, Y = F.WARM, F.YEAR
KINDS = ("RISE", "DROP", "DROP-RISE", "RISE-DROP")
L = lambda lo, hi: (math.log1p(lo), math.log1p(hi))
SIZE = {"btc": dict(rise=L(.25, 2.5), drop=L(-.75, -.25), dleg=L(-.6, -.2), uleg=L(.25, 2.0)),
        "gold": dict(rise=L(.10, .5), drop=L(-.35, -.10), dleg=L(-.3, -.08), uleg=L(.10, .45))}


def source(half):
    """Weekly blocks from alternate half-years: half 0 = 2020H1, 2021H1, ... (training); 1 = the others (test)."""
    Db, Dg = F.history(); W = F.weekly(Db, Dg, sim.DEV[0])
    k = next(i for i, d in enumerate(Db.days) if d >= sim.DEV[0] and d.weekday() == 0)
    h = np.array([(Db.days[k + 7 * j].month > 6) for j in range(len(W["rb"]))]).astype(int)
    return {a: v[h == half] for a, v in W.items()}


def push(rng, r, dec, a, z, X):
    """Bend path returns r so each path's leg [a, z) ends at log move X, with uneven weekly pushes."""
    n, T = r.shape; t = np.arange(T)[None]
    m = (t >= a[:, None]) & (t < z[:, None]) & dec
    g = np.repeat(rng.exponential(1, (n, T // 7 + 1)), 7, 1)[:, :T] * m
    g /= g.sum(1, keepdims=True); e = np.log1p(r)
    return np.expm1(e + g * (X - (e * m).sum(1))[:, None])


def futures(W, n, seed, kinds=KINDS):
    """n paths; each asset's kind drawn independently and evenly. Returns P plus kind index and turning day per asset."""
    P = F.resample(W, n, W0 + Y, 4.0, seed); rng = np.random.default_rng([seed, 7]); P["kind"], P["turn"] = {}, {}
    for a, r, d in (("btc", "rb", "db"), ("gold", "rg", "dg")):
        mu = W[r][W[d]].mean(); 
        if kinds != ("AS-HISTORY",): P[r] = P[r] - mu * P[d]
        k = rng.permutation(np.arange(n) % len(kinds)); S = SIZE[a]; u = lambda q: rng.uniform(*S[q], n)
        s, e = np.full(n, W0), np.full(n, W0 + Y); turn = W0 + (rng.uniform(.25, .75, n) * Y).astype(int)
        name = np.array(kinds)[k]; one = np.where(name == "RISE", u("rise"), u("drop"))
        one = np.where(name == "SIDEWAYS", rng.uniform(-.05, .05, n), one)
        two = (name == "DROP-RISE") | (name == "RISE-DROP"); dn, up = u("dleg"), u("uleg")
        X1 = np.where(name == "DROP-RISE", dn, np.where(name == "RISE-DROP", up, one)); X2 = np.where(name == "DROP-RISE", up, dn)
        if kinds != ("AS-HISTORY",):
            P[r] = push(rng, P[r], P[d], s, np.where(two, turn, e), X1)
            j = np.flatnonzero(two); P[r][j] = push(rng, P[r][j], P[d][j], turn[j], e[j], X2[j])
        P["kind"][a], P["turn"][a] = k, np.where(two, turn, -1)
    return P


def asset(P, a):
    r, d, f = ("rb", "db", "fb") if a == "btc" else ("rg", "dg", "fg")
    return 100 * np.cumprod(1 + P[r], 1), P[d], P[f]
