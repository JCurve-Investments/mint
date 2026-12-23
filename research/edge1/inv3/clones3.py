"""EDGE-1 inv3: the ten clones. X = dict of arrays (weeks, markets); every fit sees only the weeks and markets it is given."""
import numpy as np, warnings; warnings.filterwarnings("ignore")
CLUES = "carry macro oi_class oi_own traders conc link".split(); CTRL = "m1 m3 m12 volr".split(); NAMES = "D1 D2 W1 W2 C1 R1 V1 V2 A1 A2".split(); FAM = dict(D1="direction", D2="direction", W1="major winner", W2="major winner", C1="continuation", R1="regime", V1="expected value", V2="expected value", A1="adaptive", A2="adaptive"); PEN = 300.; EFF = 4.
def ridge(X, y, w=None, pen=None): w = np.ones(len(y)) if w is None else w; pen = PEN if pen is None else pen; return np.linalg.solve((X * w[:, None]).T @ X / EFF + pen * np.eye(X.shape[1]), (X * w[:, None]).T @ y / EFF)
class Data:
    def __init__(s, P, y, mac, cls): s.X = np.stack([P[k] for k in CLUES], 2); s.C = np.stack([P[k] for k in CTRL], 2); s.y = np.clip(y, -3, 3); s.mac = mac; s.cls = np.array(cls)
def zstate(M, tr): m, sd = M[tr].mean(0), M[tr].std(0) + 1e-9; return (M - m) / sd
def fit(name, d, wk, mk, pen=None):
    """wk: training weeks (indices), mk: training markets (indices). Returns score(weeks, markets) for any market."""
    I = np.ix_(wk, mk); y = d.y[I]; ok = np.isfinite(y); X = d.X[I][ok]; yy = y[ok]; C = d.C[I][ok]
    if name in ("D1", "V1", "A1"): b = ridge(X, yy, pen=pen); return lambda w, m: d.X[np.ix_(w, m)] @ b
    if name == "A2": age = (wk.max() - wk)[:, None].repeat(len(mk), 1)[ok] / 52.; b = ridge(X, yy, .5 ** (age / 3), pen); return lambda w, m: d.X[np.ix_(w, m)] @ b
    if name == "D2":
        g = d.cls[mk][None].repeat(len(wk), 0)[ok]; b = ridge(X, yy, pen=pen); e = {k: ridge(X[g == k], yy[g == k] - X[g == k] @ b, pen=pen) for k in set(g)}; z = np.zeros(len(b)); return lambda w, m: np.stack([d.X[w, j] @ (b + e.get(d.cls[j], z)) for j in m], 1)
    if name in ("W1", "W2"):
        t = np.where(yy > 1.25, 1., 0.) - np.where(yy < -1.25, 1., 0.)
        if name == "W1": b = ridge(X, t, pen=pen); return lambda w, m: d.X[np.ix_(w, m)] @ b
        from sklearn.ensemble import HistGradientBoostingRegressor as H
        F = np.c_[X, C[:, 1:3]]; h = H(max_iter=60, learning_rate=.05, max_depth=2, min_samples_leaf=400, l2_regularization=50., random_state=960001, early_stopping=False).fit(F, t); return lambda w, m: h.predict(np.concatenate([d.X[np.ix_(w, m)], d.C[np.ix_(w, m)][..., 1:3]], 2).reshape(-1, F.shape[1])).reshape(len(w), len(m))
    if name == "C1":
        def F(X, C): t = np.sign(np.sign(C[..., :3]).sum(-1)); a = np.abs(C[..., :3].mean(-1)); return np.concatenate([X * t[..., None], np.ones(t.shape + (1,)), a[..., None], C[..., 3:4]], -1), t
        f, t = F(X, C); k = t != 0; b = ridge(f[k], (t * yy)[k], pen=pen)
        def s(w, m): f, t = F(d.X[np.ix_(w, m)], d.C[np.ix_(w, m)]); return t * np.maximum(f @ b, 0)
        return s
    if name == "R1":
        from sklearn.cluster import KMeans
        Z = d.mac; m0, s0 = Z[wk].mean(0), Z[wk].std(0) + 1e-9; km = KMeans(2, n_init=10, random_state=960002).fit((Z[wk] - m0) / s0); st = km.predict((Z - m0) / s0); g = st[wk][:, None].repeat(len(mk), 1)[ok]; b = ridge(X, yy, pen=pen); e = [ridge(X[g == k], yy[g == k] - X[g == k] @ b, pen=pen) for k in (0, 1)]
        f = lambda w, m: np.stack([d.X[i][m] @ (b + e[st[i]]) for i in w]); f.state = st; f.slopes = [b + e[0], b + e[1]]; return f
    if name == "V2":
        Y = d.y[:, mk]; q = np.nan_to_num(Y); H = sum(np.vstack([q[h:], np.full((h, q.shape[1]), np.nan)]) for h in range(4)) / 2; H = H[wk]; H[-3:] = np.nan; k = np.isfinite(H) & ok; b = ridge(d.X[I][k], H[k], pen=(PEN if pen is None else pen)); return lambda w, m: d.X[np.ix_(w, m)] @ b
def adaptive_run(name, d, years, first, mk, out, pen=None):
    """Refit every January on the training markets only."""
    s = np.full((len(years), len(out)), np.nan)
    for yr in np.unique(years[years >= first]): tr = np.flatnonzero(years < yr)[:-1]; i = np.flatnonzero(years == yr); s[i] = fit(name, d, tr, mk, pen)(i, out)
    return s
def book(s, y, V, band=False, cost=.0004):
    """Weekly result; risk by score, unit = mean size of past scores; costs on changes. y in volatility units, V = weekly volatility."""
    T, n = s.shape; q = np.where(np.isfinite(y), np.nan_to_num(s), 0.); a = np.abs(q).sum(1) / np.maximum(np.isfinite(y).sum(1), 1); c = np.r_[0, np.cumsum(a)]; t = np.arange(1, T + 1); lo = np.maximum(t - 156, 0); u = np.maximum((c[t] - c[lo]) / (t - lo), 1e-9)     # size known now
    w = np.nan_to_num(np.clip(q / u[:, None], -2, 2) / n ** .5 / V)
    if band:                                    # trade only when the forecast gain of moving, over four weeks, beats the cost of moving
        h = w[0].copy()
        for t in range(T): edge = np.abs(np.nan_to_num(s[t])) * np.nan_to_num(V[t]) * 4; mv = (edge > 2 * cost) | (np.sign(h) != np.sign(w[t])) & (edge > cost) | ~np.isfinite(y[t]); h = np.where(mv, w[t], h); w[t] = h
    g = np.nansum(w * np.nan_to_num(y) * np.nan_to_num(V), 1); k = cost * np.abs(np.diff(w, axis=0, prepend=0)).sum(1); return g - k, g, w
