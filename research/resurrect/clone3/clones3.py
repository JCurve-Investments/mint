"""Shadow Clone V3: the clones. Each sees unlabelled weekly clue values and finished results only, pooled over markets. Output: weight per clue and week (B) in volatility units, or a forecast (trees)."""
import numpy as np
from numba import njit
from worlds3 import execute
from math import erfc
USE = .01; YR = 52
GRID = dict(  # settings that may be tuned on development worlds: the parameter list p plus K, how hard a forecast is bet
    ridge=[[pen] for pen in (100, 300, 1000, 3000, 10000)], online=[[eta, dec] for eta in (.002, .005, .015) for dec in (0., .003)],
    forget=[[hl, cus, c] for hl in (104, 260) for cus in (4., 8., 99.) for c in (1.5, 2.5)], bayes=[[pi, tau, hl, cus] for pi in (.02, .1) for tau in (.04, .08) for hl in (260., 1e6) for cus in (6., 99.)],
    screen=[[q, ex] for q in (.02, .05, .1, .2) for ex in (.5, -.5, -9.)], tree=[[r, lr, tv] for r in (20, 60) for lr in (.05,) for tv in (.5, 1.5, 2.5)], risk=[[q, 0.] for q in (.05, .2)], naive=[[2.]], random=[[0.]])
KS = (5., 10., 20.); CODE = dict(ridge=0, online=1, forget=2, bayes=3, screen=4, naive=5, random=6, risk=4)
@njit(cache=True)
def learn(X, C, y, start, kind, p, every, rnd):
    J, n, W = X.shape; B = np.zeros((J, W)); b = np.zeros(J); S = np.zeros((J, J)); A = np.zeros(J); V = np.zeros(J); N = np.zeros(J); A2 = np.zeros(J); V2 = np.zeros(J); G = np.eye(4) * 200.; c = np.zeros(4); cus = np.zeros(J); yy = 0.; ny = 0.; f = np.ones(4)
    lam = .5 ** (1 / p[0]) if kind == 2 else .5 ** (1 / p[2]) if kind == 3 else 1.; l2 = .5 ** (1 / 52.); lim = p[1] if kind == 2 else p[3] if kind == 3 else 99.; pj = np.zeros(J); bc = np.zeros(4)
    for w in range(start, W):
        if w > start:
            if w % every == 0: bc = np.linalg.solve(G, c)
            pj[:] = 0.; S *= lam; m = 0
            for i in range(n):
                v = y[i, w - 1]
                if not np.isfinite(v): continue
                m += 1; f[1] = C[0, i, w - 1]; f[2] = C[1, i, w - 1]; f[3] = C[2, i, w - 1]; e = v
                for a in range(4): e -= bc[a] * f[a]
                for a in range(4):
                    c[a] += f[a] * v
                    for d in range(4): G[a, d] += f[a] * f[d]
                yy += e * e; ny += 1
                for j in range(J):
                    xj = X[j, i, w - 1]; pj[j] += xj * e
                    for q in range(j + 1): S[j, q] += xj * X[q, i, w - 1]
            for j in range(J):
                if lim < 99 and V[j] > 0 and N[j] > 26:                           # change detector: results fall short of half of what the record promised
                    sd = (V[j] / N[j]) ** .5; mu = abs(A[j]) / N[j] / sd; cus[j] = max(0., cus[j] + mu / 2 - np.sign(A[j]) * pj[j] / sd) if abs(A[j]) > 1.5 * V[j] ** .5 else 0.
                    if cus[j] > lim: A[j] = 0.; V[j] *= 26. / N[j]; N[j] = 26.; cus[j] = 0.
                A[j] = lam * A[j] + pj[j]; V[j] = lam * V[j] + pj[j] ** 2; N[j] = lam * N[j] + 1; A2[j] = l2 * A2[j] + pj[j]; V2[j] = l2 * V2[j] + pj[j] ** 2
            if kind == 1 and m > 0:
                g = pj.copy()
                for j in range(J):
                    for i in range(n):
                        if np.isfinite(y[i, w - 1]):
                            h = 0.
                            for q in range(J): h += b[q] * X[q, i, w - 1]
                            g[j] -= X[j, i, w - 1] * h
                b = b * (1 - p[1]) + p[0] * g / m ** .5 / (1 + (w - start) / 104.) ** .5
        if w >= start + 26 and w % every == 0 and kind != 1:
            F = S + S.T
            for j in range(J): F[j, j] /= 2
            dg = np.diag(F) + 1e-9; t = A / np.sqrt(V + 1e-9)
            if kind == 0: b = np.linalg.solve(F + p[0] * np.eye(J), A)
            if kind == 2:                                                          # each clue keeps its own memory; joint weights from the clue correlations; weak ones shrink to nothing
                R = F / np.sqrt(np.outer(dg, dg)); u = A / (N * dg / dg.max() * dg.max() / max(N.max(), 1.) + 1e-9); sh = np.maximum(0., 1 - (p[2] / (np.abs(t) + 1e-9)) ** 2); b = np.linalg.solve(.8 * R + .2 * np.eye(J), u) * sh
            if kind == 3:                                                          # spike and slab, variational: chance that a clue is real x its size
                s2 = yy / ny; de = 0.; 
                for j in range(J): de += (V[j] / (dg[j] * s2 * N[j] / max(N.max(), 1.) + 1e-9)) / J
                s2 *= max(de, .6); mu = b.copy(); al = np.ones(J) * p[0]; mu[:] = 0.; lo = np.log(p[0] / (1 - p[0])); Fj = F.copy(); 
                k = N / max(N.max(), 1.)
                for it in range(30):
                    for j in range(J):
                        r = A[j]
                        for q in range(J):
                            if q != j: r -= Fj[j, q] * k[j] * al[q] * mu[q]
                        vj = 1 / (dg[j] * k[j] / s2 + 1 / p[1] ** 2); mu[j] = vj * r / s2; z = lo + .5 * np.log(vj / p[1] ** 2) + .5 * mu[j] ** 2 / vj; al[j] = 1 / (1 + np.exp(-min(max(z, -30.), 30.)))
                b = al * mu
            if kind == 4:                                                          # false-discovery screen (Benjamini-Hochberg), then each accepted clue must add to those before it
                pv = np.array([erfc(abs(x) / 2 ** .5) for x in t]); o = np.argsort(pv); k = 0
                for r in range(J):
                    if pv[o[r]] <= p[0] * (r + 1) / J: k = r + 1
                b = np.zeros(J); L = np.zeros(J, np.int64); m = 0
                for r in range(k):
                    j = o[r]; ok = np.sign(A[j]) * A2[j] / np.sqrt(V2[j] + 1e-9) > p[1]
                    for q in range(m):
                        if abs(F[j, L[q]]) / np.sqrt(dg[j] * dg[L[q]]) > .6: ok = False
                    if ok: L[m] = j; m += 1
                if m > 0:
                    I = L[:m]; M = np.empty((m, m)); a_ = np.empty(m)
                    for r in range(m):
                        a_[r] = A[I[r]] * (1 - 1 / max(t[I[r]] ** 2, 1.))
                        for q in range(m): M[r, q] = F[I[r], I[q]]
                    x = np.linalg.solve(M + 1. * np.eye(m), a_)
                    for r in range(m): b[I[r]] = x[r]
            if kind == 5:
                b = np.where(np.abs(t) > p[0], np.sign(t) * .05, 0.)
            if kind == 6 and (w - start) % 52 < every: b = np.zeros(J); b[int(rnd[w] * J)] = .05; b[int(rnd[w - 1] * J)] = -.05
        B[:, w] = b
    return B
# ------------------------------------------------------------------ trees
@njit(cache=True)
def boost(F, y, rounds, lr, leaf):
    """Boosted trees of depth 2 on features cut in 8 bins (F: uint8, features x cases)."""
    K, N = F.shape; f = np.zeros(N); T = np.zeros((rounds, 6), np.int64); L = np.zeros((rounds, 4)); node = np.zeros(N, np.int64)
    for r in range(rounds):
        e = y - f; node[:] = 0
        for d in range(2):
            for q in range(d + 1):
                bs = 0.; bj = 0; bc = 8; h = np.zeros((K, 8)); c = np.zeros((K, 8))
                for j in range(K):
                    for i in range(N):
                        if node[i] == q: h[j, F[j, i]] += e[i]; c[j, F[j, i]] += 1
                    ts, tc = h[j].sum(), c[j].sum(); a = 0.; m = 0.
                    for u in range(7):
                        a += h[j, u]; m += c[j, u]
                        if m >= leaf and tc - m >= leaf:
                            s = a * a / (m + 50) + (ts - a) ** 2 / (tc - m + 50) - ts * ts / (tc + 50)
                            if s > bs: bs = s; bj = j; bc = u
                T[r, 2 * (d + q)] = bj; T[r, 2 * (d + q) + 1] = bc
            for i in range(N): q = node[i]; k = d + q; node[i] = 2 * q + (1 if F[T[r, 2 * k], i] > T[r, 2 * k + 1] else 0)
        s = np.zeros(4); m = np.zeros(4)
        for i in range(N): s[node[i]] += e[i]; m[node[i]] += 1
        L[r] = lr * s / (m + 50)
        for i in range(N): f[i] += L[r, node[i]]
    return T, L
@njit(cache=True)
def tpred(T, L, F):
    N = F.shape[1]; o = np.zeros(N)
    for r in range(len(T)):
        for i in range(N): q = 1 if F[T[r, 0], i] > T[r, 1] else 0; k = 1 + q; q = 2 * q + (1 if F[T[r, 2 * k], i] > T[r, 2 * k + 1] else 0); o[i] += L[r, q]
    return o
CUTS = np.array([-1.15, -.67, -.32, 0., .32, .67, 1.15])
def trees(X, C, y, start, p):
    """Refitted yearly. The last fifth of the record is its own exam: the forecast is used only when it scored t > p[2] there."""
    J, n, W = X.shape; Z = np.concatenate([X, C / 1.2]); F = np.searchsorted(CUTS, Z).astype(np.uint8); f = np.zeros((n, W)); B = np.zeros((J, W)); y0 = np.nan_to_num(np.clip(y, -3, 3)); S = lambda a, b: F[:, :, a:b].reshape(J + 3, -1)
    for w in range(start + YR, W, YR):
        cut = start + int(.8 * (w - start)); leaf = max(20, n * (w - start) // 25); T, L = boost(S(start, cut), y0[:, start:cut].ravel(), p[0], p[1], leaf); q = (tpred(T, L, S(cut, w - 1)).reshape(n, -1) * y0[:, cut:w - 1]).sum(0)
        if q.std() > 0 and q.mean() / q.std() * len(q) ** .5 > p[2]:
            T, L = boost(S(start, w - 1), y0[:, start:w - 1].ravel(), p[0], p[1], leaf); e = min(w + YR, W); h = tpred(T, L, S(w, e)).reshape(n, -1); h = h - tpred(T, L, S(start, w - 1)).mean(); f[:, w:e] = h; a = X[:, :, start:w - 1].reshape(J, -1); t = tpred(T, L, S(start, w - 1)); B[:, w:e] = np.linalg.solve(a @ a.T + 10 * np.eye(J), a @ (t - t.mean()))[:, None]
    return f, B
# ------------------------------------------------------------------ positions
@njit(cache=True)
def positions(f, v, cost, K, theta=1., width=.15):
    """Forecast to position: K x forecast, at most 1; nothing when four weeks of forecast gain do not pay a round trip; small changes ignored."""
    n, W = f.shape; o = np.zeros((n, W))
    for i in range(n):
        h = 0.
        for w in range(W):
            x = f[i, w]; t = min(max(K * x, -1.), 1.) if np.isfinite(x) else 0.
            if abs(x) * 4 * v[i, w] * 5 ** .5 < theta * 2 * cost[i]: t = 0.
            if abs(t - h) > width or (t == 0. and h != 0.): h = t
            o[i, w] = h
    return o
def core(C): return (C > 0).mean(0)
def unit(d): return np.minimum(.10 / (d["v"] * 260 ** .5), 4.) / len(d["v"]) ** .5
def run(name, d, p, start, every=4):
    """B (clue weights), f (direction forecast), g (risk forecast)."""
    p = np.array(p + [0.] * 4, float); rnd = np.random.default_rng(int(abs(np.nan_to_num(d["y"][0, start])) * 1e6) % 2 ** 31).random(d["y"].shape[1]); z = np.zeros_like(d["y"])
    if name == "tree": f, B = trees(d["X"], d["C"], d["y"], start, [int(p[0]), p[1], p[2]]); return B, f, z
    if name == "risk": B = learn(d["X"], np.abs(d["C"]), np.clip(d["yv"], -2, 2), start, 4, p - np.array([0, 9, 0, 0, 0.] + [0.] * (len(p) - 5)), every, rnd); return B, z, np.einsum("jw,jiw->iw", B, d["X"])
    B = learn(d["X"], d["C"], d["y"], start, CODE[name], p, every, rnd); return B, np.einsum("jw,jiw->iw", B, d["X"]), z
def trade(d, f, g, K, cr=None, late=0, mult=1., real_world=True):
    """Weekly account results: core, core with the clone's bets, the bets alone."""
    c = core(d["C"]) if cr is None else cr; o = positions(f, d["v"], d["cost"], K); u = unit(d); tot = c * np.exp(-np.clip(g, -.7, .7)) + o; U = d["U"]; sh = lambda x: np.concatenate([np.zeros((len(x), late)), x[:, :x.shape[1] - late]], 1) if late else x; r = np.expm1(np.clip(d["r"], -.6, .6)); s = np.repeat(d["v"], 5, 1); s = np.c_[s[:, :1], s[:, :-1]]
    out = [execute(np.c_[np.zeros((len(u), 1)), sh(q * u)[:, :-1]], r, s, d["norm"], d["cost"] * mult, U[0], U[1], U[2], U[3], real_world) for q in (c, tot, o)]; return out, o
