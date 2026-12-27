"""What could be learned: true spread between markets from odd/even half-years, perfect learner, years needed."""
from lib import *
MK = dev(); G = prepare(MK); GB = prepare(MK, brake=(9., 1.)); O = {}; print({g: (len(d["names"]), d["nm"]) for g, d in G.items()}); rng = np.random.default_rng(3)
def spread(D, y):
    """D [month, market, K]: differences to frozen. True mean and covariance between markets: products of odd and even half-years."""
    t = np.arange(len(D)) // 6 % 2; A, B = (np.nanmean(np.where((t == s)[:, None, None], D, np.nan), 0) * y for s in (0, 1)); ok = np.isfinite(A).all(1) & np.isfinite(B).all(1) & (np.isfinite(D[..., 0]).sum(0) >= 24); A, B = A[ok], B[ok]; mu = (A + B).mean(0) / 2; a, b = A - A.mean(0), B - B.mean(0); C = (a.T @ b + b.T @ a) / 2 / (len(a) - 1); w, V = np.linalg.eigh(C); C2 = (V * np.maximum(w, 0)) @ V.T; return mu, C, C2, w, V, ok
def line(D, y, lab, pick):
    D = D[..., pick]; mu, C, C2, w, V, ok = spread(D, y); z = rng.normal(size=(40000, len(pick))) @ (V * np.maximum(w, 0) ** .5).T + mu; sdm = np.nanstd(D[:, ok], 0) * 12 ** .5 * y / 12; sd = np.nanmean(sdm, 0)      # sd of the yearly difference, Sharpe units
    M = np.nanmean(D[:, ok], 1); s = np.isfinite(M[:, 0]); M = M[s]; pse = M.std(0) * 12 ** .5 * y / 12; av = M.mean(0) * y; nb = len(M) // 12; se = pse / (len(M) / 12) ** .5; T = np.diag(C); gain = np.maximum(z, 0).max(1).mean(); k = int(np.argmax(mu)); typ = np.sqrt(np.maximum((mu ** 2 + np.maximum(T, 0)), 1e-9)); need = (2.49 * sd / typ) ** 2
    # noise in the estimate of the spread: markets redrawn
    n = ok.sum(); bs = []
    for _ in range(200): i = rng.integers(0, n, n); X = D[:, np.flatnonzero(ok)[i]]; m2, _, _, w2, V2, _ = spread(X, y); q = rng.normal(size=(3000, len(pick))) @ (V2 * np.maximum(w2, 0) ** .5).T + m2; bs.append(np.maximum(q, 0).max(1).mean())
    return dict(markets=int(n), settings=lab, average_difference=mu, error_of_average=se, true_spread_between_markets=np.sign(T) * np.abs(T) ** .5, yearly_sd_one_market=sd, yearly_sd_pool=pse, perfect_learner_gain=float(gain), perfect_gain_se_over_markets=float(np.std(bs)), best_same_setting_for_all=float(max(mu.max(), 0)), years_one_market=need, years_pool=(2.49 * pse / np.maximum(np.abs(mu), 1e-3)) ** 2)
def null(D, y, B=60):
    """perfect-learner figure when markets do NOT differ: each market's departures from the common month get random signs by half-year"""
    o = []; C = np.nanmean(D, 1, keepdims=True); E = D - C; h = np.arange(len(D)) // 6
    for _ in range(B): s = rng.choice([-1., 1.], (h.max() + 1, D.shape[1], 1))[h]; mu, _, _, w, V, _ = spread(C + E * s, y); z = rng.normal(size=(3000, len(w))) @ (V * np.maximum(w, 0) ** .5).T + mu; o.append(np.maximum(z, 0).max(1).mean())
    return [float(np.mean(o)), float(np.std(o))]
for g, d in G.items():
    X = d["X"]; D = X - X[..., F0:F0 + 1]; y = yr(g); q = {}
    q["length"] = line(D, y, [f"x{a:.2g}" for a in LM if a != 1], [ARMS.index((a, 20)) for a in LM if a != 1]); q["vol memory"] = line(D, y, ["10", "40"], [ARMS.index((1, 10)), ARMS.index((1, 40))]); q["both"] = line(D, y, "14 others", [i for i in range(NA) if i != F0]); q["both"]["same figure if markets do not differ"] = null(D[..., [i for i in range(NA) if i != F0]], y); print(g, "null", q["both"]["same figure if markets do not differ"]); B = GB[g]["X"][..., F0:F0 + 1] - X[..., F0:F0 + 1]; q["no brake"] = line(B, y, ["no brake"], [0])
    # the rule's own Sharpe: spread between markets, value of knowing its sign, years needed
    x = X[..., F0:F0 + 1]; mu, C, C2, w, V, ok = spread(x, y); t = max(C[0, 0], 0) ** .5; z = rng.normal(size=100000) * t + mu[0]; sd = float(np.nanmean(np.nanstd(x[:, ok], 0)) * 12 ** .5 * y / 12)
    q["trade or stay out"] = dict(mean_sharpe=mu[0], true_spread=t, share_below_zero=float((z < 0).mean()), perfect_gain=float(np.maximum(-z, 0).mean()), yearly_sd=sd, years_for_Sharpe=[[s, (2.49 * sd / s) ** 2] for s in (.25, .5, 1., 1.5)])
    # memory of the setting: does this year's advantage say anything about next year's?
    YR = {}
    nY = len(D) // 12; A = np.array([np.nanmean(D[12 * i:12 * i + 12], 0) for i in range(nY)]) * y; cnt = np.array([np.isfinite(D[12 * i:12 * i + 12, :, 0]).sum(0) for i in range(nY)]); A[cnt < 9] = np.nan; P = np.array([np.nanmean(A[:i], 0) if i else A[0] * np.nan for i in range(nY)]); S = []; SP = []
    keep = [i for i in range(NA) if i != F0]
    for i in range(1, nY):
        for m in range(A.shape[1]):
            if np.isfinite(A[i, m, 0]) and np.isfinite(P[i, m, 0]): a, b = A[i, m, keep], P[i, m, keep]; S.append((i, (b * a).sum(), (b * b).sum()))
        pm = np.nanmean(P[i], 0)[keep]; am = np.nanmean(A[i], 0)[keep]
        if np.isfinite(pm).all() and np.isfinite(am).all(): SP.append(((pm * am).sum(), (pm * pm).sum()))
    S = pd.DataFrame(S, columns=["i", "xy", "xx"]).groupby("i").sum().values; SP = np.array(SP); j = lambda n: rng.integers(0, n, (2000, n)); f = lambda Z: Z[..., 0].sum(-1) / Z[..., 1].sum(-1); q["slope of next year's advantage on the past one"] = dict(own=[float(f(S)), float(f(S[j(len(S))]).std())], pool=[float(f(SP)), float(f(SP[j(len(SP))]).std())], years=len(S)); O[g] = q
    for k, v in q.items(): print(g, k, json.dumps(clean({a: (b.tolist() if isinstance(b, np.ndarray) else b) for a, b in v.items()})))
O = {g: {k: {a: (b.tolist() if isinstance(b, np.ndarray) else b) for a, b in v.items()} for k, v in q.items()} for g, q in O.items()}; 
S = rng.normal(.85, .41, 200000); sg = .142; U = lambda w, lam: w * S * sg - lam / 2 * w * w * sg * sg
O["risk level (belief .85 (.41), swing 14.2%)"] = {f"caution {lam}": dict(perfect_gain_points_size_at_most_1=100 * float((U(np.clip(S / lam / sg, 0, 1), lam) - U(1., lam)).mean()), perfect_gain_points_size_at_most_1_5=100 * float((U(np.clip(S / lam / sg, 0, 1.5), lam) - U(1., lam)).mean()), frozen_1_5_gain=100 * float((U(1.5, lam) - U(1., lam)).mean())) for lam in (1, 2, 4)}
O["cost level"] = dict(noise_of_one_fill_pct=.07, mean_cost_pct=.12, fills_for_error_of_a_fifth=float((1.0 * .07 / (.2 * .12)) ** 2), fills_a_year_four_books=100)
print(clean({k: v for k, v in O.items() if k not in PP})); save("part1", O)
