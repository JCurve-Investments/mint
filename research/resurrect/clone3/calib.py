"""Fit the four generators on data before 2021 and compare with real markets before 2021 and, unseen, 2021 to June 2025."""
from worlds3 import *
from worlds3 import _ew
import warnings; warnings.filterwarnings("ignore")
WIN = 1170                                               # 4.5 years: the length of the unseen period
@njit(cache=True)
def trades(r, L1, cost):
    """Long above the price L1 days ago. Returns daily pnl at 10% risk, list of trade results, lengths, turnover."""
    T = len(r); l = np.zeros(T + 1)
    for t in range(T): l[t + 1] = l[t] + r[t]
    v = (r[:60] ** 2).mean(); h = 0.; o = np.zeros(T); R = []; D = []; a = 0; tr = 0.; turn = 0.
    for t in range(T):
        o[t] = h * r[t]; tr += o[t]; v = .97 * v + .03 * r[t] ** 2; on = t >= L1 and l[t + 1] > l[t + 1 - L1]; w = min(.10 / (v * 260) ** .5, 3.) if on else 0.
        if (w > 0) != (h > 0) or abs(w - h) > .2 * max(h, .05):
            if h > 0 and w == 0: R.append(tr); D.append(t - a)
            if h == 0 and w > 0: a = t; tr = 0.
            o[t] -= cost * abs(w - h); tr -= cost * abs(w - h); turn += abs(w - h); h = w
    return o, np.array(R), np.array(D), turn
def acf(x, k): x = x - x.mean(); return float((x[k:] * x[:-k]).mean() / (x * x).mean())
NAMES = ["vol", "kurtosis", "beyond3", "beyond5", "skew", "abs_acf1", "abs_acf5", "abs_acf20", "abs_acf60", "vr63", "sharpe", "fall_in_vols", "under_water_yrs", "trend_sharpe", "trade_days", "top10_share", "turnover", "cost_pct"]
def moments(r, cost=.0004, L1=30):
    s = r.std(); z = r / s; a = np.abs(np.clip(z, -8, 8)); l = np.cumsum(r); pk = np.maximum.accumulate(l); dd = (l - pk).min() / (s * 260 ** .5); uw = np.diff(np.flatnonzero(np.r_[True, l >= pk, True])).max() / 260; o, R, D, turn = trades(r, L1, cost); k63 = np.lib.stride_tricks.sliding_window_view(r, 63).sum(1); top = np.sort(R)[::-1][:max(1, round(.1 * len(R)))].sum() if len(R) else 0.; y = len(r) / 260
    return np.array([s * 260 ** .5, np.mean((z - z.mean()) ** 4), 100 * (np.abs(z) > 3).mean(), 100 * (np.abs(z) > 5).mean(), np.mean((z - z.mean()) ** 3), acf(a, 1), acf(a, 5), acf(a, 20), acf(a, 60), k63.var() / (63 * s * s), r.mean() / s * 260 ** .5, dd, uw, o.mean() / (o.std() + 1e-12) * 260 ** .5, np.mean(D) if len(D) else np.nan, top / R[R > 0].sum() if (R > 0).any() else np.nan, turn / y, 100 * turn * cost / y])
FITM = [1, 2, 3, 5, 6, 7, 8, 9, 13]; COST = [.001, .0005, .0004]
def wins(r, c): return np.array([moments(r[a:a + WIN], c) for a in range(0, len(r) - WIN + 1, max(1, (len(r) - WIN) // 3 or 1))][:4])
def em(r, K=3, it=150):
    """Hidden Markov model with normal noise."""
    v0 = r.var(); sd = np.sqrt(v0) * np.array([.55, 1., 1.9]); mu = np.full(K, r.mean()); P = np.full((K, K), .01); np.fill_diagonal(P, .98); T = len(r)
    for _ in range(it):
        B = np.exp(-.5 * ((r[:, None] - mu) / sd) ** 2) / sd + 1e-12; A, c = _fwd(B, P); G, X = _bwd(B, P, A, c); P = X / X.sum(1, keepdims=True); w = G.sum(0); mu = (G * r[:, None]).sum(0) / w; sd = np.sqrt((G * (r[:, None] - mu) ** 2).sum(0) / w)
    return P, mu, sd
@njit(cache=True)
def _fwd(B, P):
    T, K = B.shape; A = np.zeros((T, K)); c = np.zeros(T); p = np.ones(K) / K
    for t in range(T): p = (p @ P if t else p) * B[t]; c[t] = p.sum(); p = p / c[t]; A[t] = p
    return A, c
@njit(cache=True)
def _bwd(B, P, A, c):
    T, K = B.shape; b = np.ones(K); G = np.zeros((T, K)); X = np.zeros((K, K)); G[-1] = A[-1]
    for t in range(T - 2, -1, -1):
        for i in range(K):
            for j in range(K): X[i, j] += A[t, i] * P[i, j] * B[t + 1, j] * b[j] / c[t + 1]
        b = P @ (B[t + 1] * b) / c[t + 1]; G[t] = A[t] * b; G[t] /= G[t].sum()
    return G, X
def smm(gen, target, spread, base, lo, hi, seed, tries=400, paths=24):
    """Random search: the setting whose average behaviour is closest to the real averages."""
    g = np.random.default_rng(seed); best = (9e9, None); T = WIN + 250; z = np.zeros((paths, T)); m = np.ones((paths, T)); f = lambda: g.standard_normal((paths, T)); E = np.clip(g.standard_t(5, (paths, T)) / (5 / 3) ** .5, -9, 9); A, B, C, U = f(), f(), f(), g.random((paths, T)); b = np.full(paths, base)
    for k in range(tries):
        q = lo + (hi - lo) * g.random(len(lo)) if k < tries // 2 else np.clip(best[1] + .12 * (hi - lo) * g.standard_normal(len(lo)), lo, hi); p = np.tile(q, (paths, 1)); r = (g_sv(p, b, z, m, A, B, C, U, E) if gen == "sv" else g_agents(p, b, z, m, A, E))[0][:, 250:]
        if not np.isfinite(r).all() or (r.std(1) < 1e-6).any(): continue
        M = np.nanmean([moments(x) for x in r], 0); d = float((((M - target) / spread)[FITM] ** 2).sum() + 4 * (np.log(M[0] / target[0]) * 3) ** 2 + ((M[10] - target[10]) / .4) ** 2)
        if d < best[0]: best = (d, q, M)
    return best
if __name__ == "__main__":
    R = real(); names = list(R.columns); pre = R[:"2020-12-31"]; post = R["2021":]; one = lambda a, c: a[c].dropna().values; ci = lambda c: COST[0 if c == "BTC" else 1 if c == "GC" else 2]; real_pre = {c: wins(one(pre, c), ci(c)) for c in names}; real_post = {c: moments(one(post, c), ci(c)) for c in names}; group = lambda c: "btc" if c == "BTC" else "gold" if c == "GC" else "futures"; G3 = ["btc", "gold", "futures"]
    T3 = {k: np.nanmean([real_pre[c].mean(0) for c in names if group(c) == k], 0) for k in G3}; SP = np.nanstd([real_pre[c].mean(0) for c in names if group(c) == "futures"], 0) + 1e-6; sd = np.array([one(pre, c).std() for c in names])
    hm = [em(one(pre, c)) for c in names]; X = pre["2013":]; keep = X.notna().sum(axis=1) >= 14; X = X[keep].fillna(0.).values.T; X = np.clip(X, -.6, .6); SS = _ew(X, .97, (X[:, :60] ** 2).mean(1)); SS = np.c_[SS[:, :1], SS[:, :-1]]; cor = np.corrcoef(X); lead = np.linalg.eigh(cor)[1][:, -1]; sign = np.where(lead * np.sign(lead.sum()) > 0, 1., -1.)
    P = dict(names=names, sd=sd, hmm=dict(P=np.array([h[0] for h in hm]), mu=np.array([h[1] for h in hm]), sd=np.array([h[2] for h in hm])), X=X, S=SS, sign=sign); rep = {}
    lim = dict(sv=([.05, .05, 0, 0, 2.5, -.2, 0, .4], [.7, .5, .08, .01, 6, 1.6, 2., .8]), agents=([0, 0, .03, .6, 0, 1, -.2, .2], [6, .02, .22, .95, 2.5, 4, 1.4, 1.1]))
    for gen in ("sv", "agents"):
        out = []
        for j, k in enumerate(G3): d, q, M = smm(gen, T3[k], SP, np.mean([s for s, c in zip(sd, names) if group(c) == k]), *map(np.array, lim[gen]), 3000100 + j); out.append(q); rep[f"{gen}_{k}"] = dict(distance=d, setting=list(q))
        P[gen] = np.array(out)
    # agents and sv: rescale so that realised volatility equals the target
    pickle.dump(P, open(f"{HERE}/out/calib.pkl", "wb"))
    tab = []; hw = {}
    for gen in GENS:
        for k in G3:
            g = np.random.default_rng(3000200); M = []; 
            for s in range(300 if k != "futures" else 400):
                c = ["BTC"] if k == "btc" else ["GC"] if k == "gold" else [names[2 + s % (len(names) - 2)]]; T = WIN + 250; r, _ = prices(gen, P, c, np.zeros((1, T)), np.ones((1, T)), g, False); M.append(moments(np.clip(r[0, 250:], -.6, .6), ci(c[0])))
            M = np.array(M); eff = 1 if k != "futures" else 19
            if k == "futures": M = np.array([np.nanmean(M[a::20][:19], 0) for a in range(20)])
            hw[gen, k] = (np.nanmean(M, 0), *np.nanquantile(M, [.05, .95], 0))
    for k in G3:
        post_ = np.nanmean([real_post[c] for c in names if group(c) == k], 0)
        for i, nm in enumerate(NAMES):
            row = dict(market=k, what=nm, real_pre2021=T3[k][i], real_2021_2025=post_[i])
            for gen in GENS: a, lo, hi = hw[gen, k]; row[gen] = a[i]; row[gen + "_range"] = f"{lo[i]:.2f}..{hi[i]:.2f}"; row[gen + "_late_ok"] = bool(lo[i] <= post_[i] <= hi[i]); row[gen + "_early_ok"] = bool(lo[i] <= T3[k][i] <= hi[i])
            tab.append(row)
    t = pd.DataFrame(tab); t.to_csv(f"{HERE}/out/realism.csv", index=False, float_format="%.3f"); json.dump(rep, open(f"{HERE}/out/calib.json", "w"), indent=1); pd.set_option("display.width", 250); print(t[["market", "what", "real_pre2021", "real_2021_2025"] + GENS + [g + "_late_ok" for g in GENS]].round(2).to_string())
