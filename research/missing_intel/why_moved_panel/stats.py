#!/usr/bin/env python3
"""MI-1 Track C2 statistics: weighted panel regression with week-cluster bootstrap, rotation placebo, forward returns."""
import numpy as np, pandas as pd
import panel as P
T = pd.Timedelta; SEED = 20261223; NB = 20000
CTRL = lambda e: [c for c in e if c.startswith("C_")]
def mat(e, F, ctrl=None):
    X = e[ctrl or CTRL(e)].astype(float); X = (X - X.mean()) / X.std().replace(0, 1); return np.c_[e[F].astype(float).values, np.ones(len(e)), X.fillna(0).values]
def codes(g): return pd.factorize(g, sort=True)[0]
def weights(e, how): return np.ones(len(e)) if how == "move" else (1 / e.groupby("day").coin.transform("size").values ** (1 if how == "day" else .5))
def fwl(X, y, w):
    sw = np.sqrt(w); Z = X[:, 1:] * sw[:, None]; f, yy = X[:, 0] * sw, y * sw; Q, _ = np.linalg.qr(Z[:, Z.std(0) > 0] if False else Z); fr, yr = f - Q @ (Q.T @ f), yy - Q @ (Q.T @ yy); return fr, yr
def crse(fr, yr, g):
    """coefficient, cluster-robust SE, effective clusters (Kish on each cluster's share of the label's information)"""
    c = fr @ yr / (fr @ fr); G = g.max() + 1; u = np.bincount(g, fr * (yr - c * fr), G); k = np.bincount(g, fr ** 2, G); return c, np.sqrt((u ** 2).sum() * G / (G - 1)) / (fr @ fr), k.sum() ** 2 / (k ** 2).sum()
def boot(X, y, w, g, nb=NB, seed=SEED):
    """whole weeks resampled with replacement, full regression refitted each time"""
    G = g.max() + 1; p = X.shape[1]; XX, Xy = np.zeros((G, p, p)), np.zeros((G, p)); o = np.argsort(g, kind="stable"); cut = np.searchsorted(g[o], np.arange(G + 1))
    for k in range(G): i = o[cut[k]:cut[k + 1]]; A = X[i] * w[i, None]; XX[k] = A.T @ X[i]; Xy[k] = A.T @ y[i]
    r = np.random.default_rng(seed); out = []
    for _ in range(0, nb, 1000):
        W = r.multinomial(G, np.ones(G) / G, 1000).astype(float); A = np.tensordot(W, XX, 1) + 1e-9 * np.eye(p); out.append(np.linalg.solve(A, (W @ Xy)[..., None])[:, 0, 0])
    return np.concatenate(out)[:nb]
def rotate(fr, yr, day, nb=5000, seed=SEED):
    """placebo: the residual label series, in time order, is rotated by a random offset of at least 5% of the sample: keeps its clustering, breaks the link"""
    n = len(fr); r = np.random.default_rng(seed); k = r.integers(int(.05 * n), int(.95 * n), nb); return np.array([np.roll(fr, i) @ yr for i in k]) / (fr @ fr)
def test(e, F, y, sg=-1, how="move", nb=NB, ctrl=None, full=True):
    ok = np.isfinite(np.asarray(y, float)); e, y = e[ok], np.asarray(y, float)[ok]
    if e[F[0]].sum() < 10: return dict(n=len(e), n_class=int(e[F[0]].sum()))
    X, w, g = mat(e, F, ctrl), weights(e, how), codes(e.week); fr, yr = fwl(X, y, w); c, se, ge = crse(fr, yr, g); b = boot(X, y, w, g, nb)
    o = dict(n=len(e), n_class=int(e[F[0]].sum()), coins=int(e.coin.nunique()), weeks=int(g.max() + 1), eff_weeks=float(ge), eff_days=float(crse(fr, yr, codes(e.day))[2]), coef=float(c), se_week=float(se), ci90=[float(q) for q in np.quantile(b, [.05, .95])], p=float((1 + (sg * b <= 0).sum()) / (nb + 1)))
    if full:
        pl = rotate(fr, yr, None); o["placebo_p"] = float((1 + (sg * pl >= sg * c).sum()) / (len(pl) + 1)); o["placebo_sd"] = float(pl.std())
        for h in (1, 2):
            q = (e.half == h).values
            if e[F[0]][q].sum() >= 10: f2, y2 = fwl(mat(e[q], F, ctrl), y[q], w[q]); a = crse(f2, y2, codes(e.week[q])); o[f"half{h}"] = [float(a[0]), float(a[1])]
    return o
def fwd(e, delay=5, hold=24, shift_days=0, px="o"):
    """log return of coin and of BTC from the bar opening (window end + delay) to the bar opening `hold` hours later. If the coin stopped trading for
    good, its last price is used; a gap in the archive longer than 1 h gives NaN. shift_days > 0 moves the window into the past (pseudo-outcomes)."""
    bt = P.k5("BTCUSDT"); t0 = e.t + T("1h") + T(minutes=delay) - T(days=shift_days); t1 = t0 + T(hours=hold)
    def at(d, t, tail):
        ts = d.t.values; i = np.searchsorted(ts, t.values.astype(ts.dtype)); j = np.minimum(i, len(ts) - 1); v = d[px].values[j].copy(); v[ts[j] - t.values.astype(ts.dtype) > np.timedelta64(1, "h")] = np.nan; v[i == len(ts)] = d.c.values[-1] if tail else np.nan; return v
    rb = np.log(at(bt, t1, False) / at(bt, t0, False)); rc = np.full(len(e), np.nan); pos = pd.Series(np.arange(len(e)), e.index)
    for s, q in e.groupby("coin"): i = pos[q.index].values; d = P.k5(s); rc[i] = np.log(at(d, t1[q.index], shift_days == 0) / at(d, t0[q.index], False))
    return rc, rb
def outcome(e, rc, rb, hold=24): return e.s.values * (rc - e.beta.values * rb) / (e.sig.values * hold ** .5)
