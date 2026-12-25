"""Q3 and Q5: ten cross-market signals; learners with guarantees; calibrated abstention and transfer. q3.py A | B | plant"""
from pan import *
from scipy.stats import rankdata, norm
SIG = ["rev1", "rev7", "mom30", "mom90", "mom180", "lowswing", "lowvolume", "lowmax", "nearhigh", "volgrowth"]; NS = len(SIG)
def panel(name, h):
    if name == "coin": T = coins(); a, b = halves(T["r"].columns); k = a if h == "A" else b if h == "B" else a + b; R, V, c = T["r"][k], T["qv"][k], T["c"][k]; u = V.rolling(30, min_periods=20).mean() > 1e6; return R, V, c, u & (R.notna().cumsum() > 90), 365, .0015, 7, "2022-01-01"
    y = pd.read_parquet(f"{RAW}/tech1/yahoo.parquet", columns=["m", "kind"]).drop_duplicates(); kd = ["share"] if name == "share" else [x for x in y.kind.unique() if x != "share"]; T = others(kd); a, b = halves(T["r"].columns); k = a if h == "A" else b if h == "B" else a + b; R, V, c = T["r"][k]["1996":], T["qv"][k]["1996":], T["c"][k]["1996":]; return R, V, c, R.notna() & (R.notna().cumsum() > 260), 252, .0005, 5, "2013-01-01"
def signals(R, V, c, u, ppy, wk):
    """rank scores in -1..1 known at each close; signs from the literature (higher = should do better)"""
    L = np.log1p(R.fillna(0)); s = vol(R); m = lambda a, b=0: (L.rolling(a - b).sum().shift(b)) / s; q = V.rolling(30, min_periods=5).mean(); F = [-m(1), -m(wk), m(30, 1), m(90, 1), m(180, 1), -s, -q, -R.rolling(30, min_periods=10).max(), c / c.rolling(180, min_periods=60).max(), V.rolling(wk, min_periods=2).mean() / q]
    return np.stack([((f.where(u)).rank(axis=1, pct=True) * 2 - 1).fillna(0).values for f in F]).astype(np.float32), s
def experts(Z, s, R, u, ppy, wk, mult=1., cost=.0015):
    """each signal as a money-neutral book with equal risk a market, one-day (signal 1) or one-week tranches; returns before scaling and gross size"""
    X, G = [], []; r = np.nan_to_num(R.values); iv = np.where(u, 1 / np.maximum(s.values, .003), 0); iv = np.nan_to_num(iv)
    for i in range(len(Z)):
        w = Z[i] * iv; w = w - iv * (w.sum(1) / np.maximum(iv.sum(1), 1e-9))[:, None]; w = w / np.maximum(np.abs(w).sum(1), 1e-9)[:, None]
        if i: w = pd.DataFrame(w).rolling(wk, min_periods=1).mean().values
        h = np.vstack([np.zeros((1, w.shape[1])), w[:-1]]); X.append((h * r).sum(1) - cost * mult * np.abs(np.diff(h, axis=0, prepend=h[:1] * 0)).sum(1)); G.append(np.abs(h).sum(1))
    X = np.array(X).T; G = np.array(G).T; sd = pd.DataFrame(X).pow(2).ewm(halflife=60, min_periods=60).mean().pow(.5).shift(1).values; k = np.where(np.isfinite(sd) & (sd > 1e-6), .10 / ppy ** .5 / np.maximum(sd, 1e-6), 0); return X * k, G * k
def run(P, X, G, cost, wk):
    """P [week, expert] weights known at the end of the week; the rest is cash"""
    T = len(X); W = np.zeros_like(X); n = T // wk
    for w in range(n): W[(w + 1) * wk:] = P[w]
    return (W * X).sum(1) - cost * (np.abs(np.diff(W, axis=0, prepend=W[:1])) * G).sum(1)
def weeks(X, wk): n = len(X) // wk; return X[:n * wk].reshape(n, wk, -1).sum(1) / (.10 / 52 ** .5)         # in weekly swings
def share(g, eta, al, cash=True):
    """fixed share (Herbster-Warmuth): exponential weights with a share always given back; cash is an expert"""
    n, K = g.shape; x = np.c_[g, np.zeros(n)] if cash else g; k = x.shape[1]; p = np.ones(k) / k; O = np.zeros((n, k))
    for t in range(n): z = p * np.exp(eta * np.clip(x[t], -4, 4)); z /= z.sum(); p = (1 - al) * z + al / k; O[t] = p
    return O[:, :K]
def coinbet(g, **_):
    """parameter-free expert betting (Orabona-Pal): each expert bets the Krichevsky-Trofimov share of its wealth on beating the mix"""
    n, K = g.shape; x = np.c_[g, np.zeros(n)]; k = K + 1; S = np.zeros(k); Wl = np.ones(k); p = np.ones(k) / k; O = np.zeros((n, k)); b = np.zeros(k)
    for t in range(n):
        l = np.clip(x[t] / 4, -1, 1); a = l - p @ l; a = np.where((b > 0) | (a > 0), a, 0); Wl *= 1 + b * a; S += a; b = S / (t + 2); q = np.maximum(b, 0) * Wl / k; p = q / q.sum() if q.sum() > 0 else np.ones(k) / k; O[t] = p
    return O[:, :K]
def thompson(g, disc):
    """chance that each expert is the best one (cash = 0) under a normal belief that forgets; the average Thompson draw"""
    n, K = g.shape; S = np.zeros(K); C = np.zeros(K); O = np.zeros((n, K)); e = np.random.default_rng(1).standard_normal((400, K)); t0 = .14                       # prior spread: yearly Sharpe 1
    for t in range(n): S = S * disc + np.clip(g[t], -4, 4); C = C * disc + 1; v = 1 / (C + 1 / t0 ** 2); d = S * v + e * v ** .5; b = d.argmax(1); q = d.max(1) > 0; O[t] = np.bincount(b[q], minlength=K) / 400
    return O
GRID = {"share": [(e, a) for e in (.03, .1, .3) for a in (.002, .02)], "thompson": [.998, .99, .97], "coinbet": [None]}
def learner(n, g, p): return share(g, *p) if n == "share" else thompson(g, p) if n == "thompson" else coinbet(g)
def fitz(X, W=None):
    m = X.mean(0) / np.maximum(X.std(0), 1e-9); return np.maximum(m, 0) / max(np.maximum(m, 0).sum(), 1e-9)
def q3(name, h, choose, ch=None, X=None, G=None, R=None):
    if X is None: R, V, c, u, ppy, cost, wk, cut = panel(name, h); Z, s = signals(R, V, c, u, ppy, wk); X, G = experts(Z, s, R, u, ppy, wk, cost=cost); X2, _ = experts(Z, s, R, u, ppy, wk, 2., cost)
    ok = np.flatnonzero((X != 0).sum(1) >= NS)[0]; X, G, X2, ix = X[ok:], G[ok:], X2[ok:], R.index[ok:]; g = weeks(X, wk); n = len(g); eqp = np.ones((n, NS)) / NS; e = np.asarray(ix < cut); l = ~e; O = {"expert Sharpe early, late": {k: [sh(X[e, i], ppy), sh(X[l, i], ppy)] for i, k in enumerate(SIG)}}; b = run(eqp, X, G, cost, wk); O["equal mix Sharpe early, late"] = [sh(b[e], ppy), sh(b[l], ppy)]; O["weeks early, late"] = [int(e.sum() / wk), int(l.sum() / wk)]
    if choose:
        O["grid"] = {k: {str(p): eq(run(learner(k, g, p), X, G, cost, wk)[e], b[e], ppy) for p in v} for k, v in GRID.items()}; return O
    b2 = run(eqp, X2, G, 2 * cost, wk); f = np.repeat(fitz(X[e])[None], n, 0); fx = run(f, X, G, cost, wk); O["fitted once"] = dict(zip(SIG, fitz(X[e])))
    for k, p in ch.items():
        x = run(learner(k, g, p), X, G, cost, wk); q = {"main: less equal mix": eq(x[l], b[l], ppy), "double cost": eq(run(learner(k, weeks(X2, wk), p), X2, G, 2 * cost, wk)[l], b2[l], ppy), "less cash": eq(x[l], b[l] * 0, ppy), "less fitted once": eq(x[l], fx[l], ppy), "early": eq(x[e], b[e], ppy), "Sharpe late": sh(x[l], ppy), "share in cash": float(1 - learner(k, g, p)[-int(l.sum() / wk):].sum(1).mean())}
        z = []
        for i in range(8):
            r_ = np.random.default_rng([5, i]); pm = np.repeat(np.array([r_.permutation(NS) for _ in range(n // 4 + 1)]), 4, 0)[:n]; z.append(run(learner(k, np.take_along_axis(g, pm, 1), p), X, G, cost, wk)[l])
        q["renamed experts less equal"] = dict(d=float(np.mean([eq(v, b[l], ppy, B=100)["d"] for v in z])), se=0.); q["less renamed"] = eq(x[l], np.mean(z, 0), ppy); O[k] = q
    O["fitted once less equal"] = eq(fx[l], b[l], ppy); return O
def tranche(pred, u, s, R, cost, wk, keep=None):
    iv = np.nan_to_num(np.where(u, 1 / np.maximum(s.values, .003), 0)); w = np.where(keep, pred, 0) if keep is not None else pred; w = w * iv; w = w / max(np.abs(pred * iv).sum(1).mean(), 1e-9); w = pd.DataFrame(w).rolling(wk, min_periods=1).mean().values; h = np.vstack([np.zeros((1, w.shape[1])), w[:-1]]); return (h * np.nan_to_num(R.values)).sum(1) - cost * np.abs(np.diff(h, axis=0, prepend=h[:1] * 0)).sum(1)
def target(R, s, u, wk):
    L = np.log1p(R.fillna(0)); y = (L.rolling(wk).sum().shift(-wk) / s / wk ** .5).where(u); y = y.sub(y.median(axis=1), axis=0); return y.clip(-4, 4).values
def ridge(Z, y, rows, lam=300.):
    A = Z[:, rows].reshape(NS, -1).T.astype(float); t = y[rows].ravel(); k = np.isfinite(t) & (np.abs(A).sum(1) > 0); A, t = A[k], t[k]; return np.linalg.solve(A.T @ A + lam * np.eye(NS), A.T @ t)
def q5(name, other, choose, lev=None):
    """fit on early years of half A, calibrate on the last quarter of those, judge half B late"""
    O = {}; Q = {}
    for h in ("A", "B"): R, V, c, u, ppy, cost, wk, cut = panel(name, h); Z, s = signals(R, V, c, u, ppy, wk); Q[h] = (R, u.values, s, Z, target(R, s, u, wk), ppy, cost, wk, np.asarray(R.index < pd.Timestamp(cut) - pd.Timedelta(days=wk * 2)))
    R, u, s, Z, y, ppy, cost, wk, e = Q["A"]; ei = np.flatnonzero(e); a = np.flatnonzero(u.any(1))[0]; ei = ei[ei >= a]; m = ei[int(.75 * len(ei))]; fit = np.zeros(len(e), bool); fit[a:m - wk] = True; cal = np.zeros(len(e), bool); cal[m:ei[-1]] = True; B = ridge(Z, y, fit)
    def pr(Z, B): return np.tensordot(B, Z, 1)
    p = pr(Z, B); k = cal[:, None] & np.isfinite(y) & u; a_, r_ = np.abs(p[k]), (np.sign(p[k]) == np.sign(y[k])).astype(float); qs = np.quantile(a_, np.linspace(0, 1, 11)); O["calibration: hit rate by tenth of size"] = [float(r_[(a_ >= qs[i]) & (a_ <= qs[i + 1])].mean()) for i in range(10)]
    LV = [0., .25, .5, .75, .9]
    # conformal: residual scores on the calibration days; chance of the right sign = share of calibration errors smaller than the forecast
    res = np.sort((np.sign(p[k]) * (p[k] - y[k]))); chance = lambda x: np.searchsorted(res, np.abs(x)) / len(res); O["conformal chance of the right sign: median, 99%, largest"] = [float(v) for v in np.quantile(chance(p[k]), [.5, .99, 1])]; O["share where a 90% interval leaves zero out"] = float((chance(p[k]) > .95).mean())
    if choose:
        full = tranche(p, u, s, R, cost, wk)[cal]; O["grid"] = {str(v): eq(tranche(p, u, s, R, cost, wk, np.abs(p) >= np.quantile(a_, v))[cal], full, ppy) for v in LV[1:]}; return O
    R, u, s, Z, y, ppy, cost, wk, e = Q["B"]; l = ~e; p = pr(Z, B); th = np.quantile(a_, lev); k = l[:, None] & np.isfinite(y) & u; O["link late"] = float(np.corrcoef(p[k], y[k])[0, 1]); lk = [np.corrcoef(p[t][k[t]], y[t][k[t]])[0, 1] for t in np.flatnonzero(l)[::wk] if k[t].sum() > 15]; O["link late by week, error"] = [float(np.mean(lk)), float(np.std(lk) / len(lk) ** .5), len(lk)]; hi = np.abs(p) >= th; O["hit rate all, kept"] = [float((np.sign(p[k]) == np.sign(y[k])).mean()), float((np.sign(p[k & hi]) == np.sign(y[k & hi])).mean()), float(hi[k].mean())]; w = lambda q, keep=None, m=1.: tranche(q, u, s, R, cost * m, wk, keep)[l]; f = w(p); x = w(p, hi)
    O["main"] = eq(x, f, ppy); O["double cost"] = eq(w(p, hi, 2.), w(p, None, 2.), ppy); O["Sharpe all, kept"] = [sh(f, ppy), sh(x, ppy)]; O["less cash"] = eq(x, f * 0, ppy); sr = s.rank(axis=1, pct=True).values; ls = sr <= hi[k].mean(); O["less calm markets only"] = eq(x, w(p, ls), ppy); g = np.random.default_rng(6); z = [w(p, g.random(p.shape) < hi[k].mean()) for _ in range(6)]; O["less random abstention"] = eq(x, np.mean(z, 0), ppy); O["neighbours"] = {str(v): eq(w(p, np.abs(p) >= np.quantile(a_, v)), f, ppy) for v in LV[1:]}
    if other:
        Ro, Vo, co, uo, _, _, wo, cu = panel(other, "A"); Zo, so = signals(Ro, Vo, co, uo, _, wo); yo = target(Ro, so, uo, wo); eo = np.asarray(Ro.index < pd.Timestamp(cu) - pd.Timedelta(days=14)); Bo = ridge(Zo, yo, eo); po = pr(Z, Bo); O["model of the other family: link, Sharpe"] = [float(np.corrcoef(po[k], y[k])[0, 1]), sh(w(po), ppy)]; O["other family's model less own"] = eq(w(po), f, ppy); bb = (B / np.linalg.norm(B) + Bo / np.linalg.norm(Bo)); O["both models less own"] = eq(w(pr(Z, bb)), f, ppy); O["weights own, other"] = {q: [float(i), float(j)] for q, i, j in zip(SIG, B, Bo)}
    return O
def show_(O, i=""):
    for k, v in O.items():
        if isinstance(v, dict) and "p" in v: print(i, k, fmt(v))
        elif isinstance(v, dict): print(i, k); show_(v, i + "  ")
        else: print(i, k, clean(v))
if __name__ == "__main__":
    mode = sys.argv[1]; RES = {}
    if mode == "A":
        for n in ("coin", "other", "share"): RES[n] = q3(n, "A", True)
        ch = {k: max(v, key=lambda p: RES["coin"]["grid"][k][str(p)]["d"] + RES["other"]["grid"][k][str(p)]["d"]) for k, v in GRID.items()}; RES["chosen"] = {k: str(v) for k, v in ch.items()}
        RES["q5"] = {n: q5(n, None, True) for n in ("coin", "other", "share")}; g = {v: RES["q5"]["coin"]["grid"][v]["d"] + RES["q5"]["other"]["grid"][v]["d"] for v in ("0.25", "0.5", "0.75", "0.9")}; RES["level"] = max(g, key=g.get)
    elif mode == "B":
        J = json.load(open(OUT + "/q3_A.json")); ch = {k: eval(v) for k, v in J["chosen"].items()}
        for n in ("coin", "other", "share"): RES[n] = q3(n, "B", False, ch)
        for n, o in (("coin", "other"), ("other", "coin"), ("share", "other")): RES["q5 " + n] = q5(n, o, False, float(J["level"]))
        RES["Q3"] = {k: join(RES["coin"][k]["main: less equal mix"], RES["other"][k]["main: less equal mix"]) for k in GRID}; RES["Q5"] = join(RES["q5 coin"]["main"], RES["q5 other"]["main"])
    show_(RES); save("q3_" + mode, RES)
