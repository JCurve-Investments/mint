"""M4: what should a learner be trained on? Planted worlds, one linear policy, five objectives."""
from mlib import *
from scipy.signal import lfilter
from scipy.optimize import minimize
HL = np.array([1, 5, 30, 1, 1, 5, 5, 30, 30, 10.]); K = 10; RID = (0., .01, .1, 1.); SM = (0, 1, 2, 5, 10, 20, 40); BASEV = .03; COSTV = .001
def world(g, T, k):
    phi = .5 ** (1 / HL); e = g.standard_normal((T + 200, K)) * (1 - phi ** 2) ** .5; Z = np.stack([lfilter([1], [1, -phi[j]], e[:, j]) for j in range(K)], 1)[200:]; a = lfilter([.16], [1, -.975], g.standard_normal(T + 200))[200:]; s = BASEV * np.exp(a - .32); y = g.standard_t(4, T) / 2 ** .5 + k / 3 ** .5 * Z[:, :3].sum(1); return Z, y, s    # Z known before the day whose vol-scaled return is y
def net(p, y, s): t = np.abs(np.diff(p, prepend=0)) * COSTV / s; x = p * y - t; return float(x.mean() / x.std() * 365 ** .5) if x.std() > 0 else 0.
def ew(p, h): return p if h == 0 else lfilter([1 - .5 ** (1 / h)], [1, -.5 ** (1 / h)], p)
def ols(Z, t, lam, w=None): return np.linalg.solve(Z.T @ Z / len(Z) + lam * np.eye(K), Z.T @ t / len(Z))
def logit(Z, t, lam):
    w = np.zeros(K)
    for _ in range(6): q = 1 / (1 + np.exp(-Z @ w)); h = q * (1 - q); w += np.linalg.solve((Z * h[:, None]).T @ Z / len(Z) + (lam + 1e-9) * .25 * np.eye(K), Z.T @ (t - q) / len(Z) - lam * .25 * w)
    return w
def netfit(Z, y, s, lam):
    dZ = np.diff(Z, axis=0, prepend=Z[:1]); c = COSTV / s; n = len(Z); m = Z.T @ y / n; A = Z.T @ Z / n + lam * np.eye(K)
    def f(w): d = dZ @ w; r = np.sqrt(d * d + 1e-8); return -w @ m + .5 * w @ A @ w + (c * r).mean(), -m + A @ w + dZ.T @ (c * d / r) / n
    return minimize(f, ols(Z, y, lam), jac=True, method="L-BFGS-B", options=dict(maxiter=80)).x
def learn(name, Z, y, s, lam):
    if name == "direction": return logit(Z, (y > 0) * 1., lam)
    if name == "return": return ols(Z, y * s, lam) / BASEV
    if name in ("scaled", "scaled_smooth"): return ols(Z, y, lam)
    return netfit(Z, y, s, lam)
pos = lambda name, w, Z, s: (Z @ w) * (BASEV / s if name == "return" else 1.)
NM = ("direction", "return", "scaled", "scaled_smooth", "net")
def one(g, k, yrs):
    Z, y, s = world(g, yrs * 365, k); Zt, yt, st_ = world(g, 20 * 365, k); c = int(.75 * len(Z)); o = {}
    for nm in NM:
        best = (-9, 0, 0)
        for lam in RID:
            w = learn(nm, Z[:c], y[:c], s[:c], lam); p = pos(nm, w, Z[c:], s[c:])
            for h in (SM if nm == "scaled_smooth" else (0,)): q = net(ew(p, h), y[c:], s[c:]); best = max(best, (q, lam, h))
        w = learn(nm, Z, y, s, best[1]); v = net(ew(pos(nm, w, Zt, st_), best[2]), yt, st_); o[nm] = v; o[nm + "_gated"] = v if best[0] > 0 else 0.
    return o
if __name__ == "__main__":
    O = {}; NW = 80
    for k in (0., .05, .10):
        g = np.random.default_rng(int(1000 * k) + 7); Z, y, s = world(g, 200 * 365, k); Zt, yt, st_ = world(g, 200 * 365, k); w0 = np.r_[1, 1, 1, np.zeros(7)] * k / 3 ** .5; orc = dict(true_forecast=net(Zt @ w0, yt, st_) if k else 0., true_smoothed=max(net(ew(Zt @ w0, h), yt, st_) for h in SM) if k else 0., net_optimum=net(Zt @ netfit(Z, y, s, 0.), yt, st_) if k else 0., gross_optimum=k * 365 ** .5)
        O[f"{k:.2f}"] = dict(best_possible=orc)
        for yrs in (2, 5, 10, 20, 50): d = pd.DataFrame([one(np.random.default_rng([int(1000 * k), yrs, i]), k, yrs) for i in range(NW)]); O[f"{k:.2f}"][str(yrs)] = {c: [float(d[c].mean()), float(d[c].std() / NW ** .5)] for c in d} | dict(net_minus_scaled=[float((d.net - d.scaled).mean()), float((d.net - d.scaled).std() / NW ** .5)], share_net_positive=float((d.net > 0).mean()))
        print(k, orc); print(pd.DataFrame({q: {c: v[0] if isinstance(v, list) else v for c, v in r.items()} for q, r in O[f"{k:.2f}"].items() if q != "best_possible"}).round(2).to_string(), flush=True)
    save("M4_learning", O)
