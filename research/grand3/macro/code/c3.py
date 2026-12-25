"""What to predict: seven profit-type targets and risk, same clues, same shrunken line, same decision. usage: c3.py oracle|first|final [shares]"""
import sys, json, warnings
from mk import *
warnings.filterwarnings("ignore"); SH = "shares" in sys.argv; s_ = "sh" if SH else "mk"; mode = sys.argv[1]
T = pd.read_parquet(RUN + f"trades_{s_}.parquet").reset_index(drop=True); R = pd.read_parquet(RUN + f"trades_R_{s_}.parquet"); N = len(CAL)
PT = ["direction", "profit", "net", "updown", "goes_on", "length", "reward"]; RT = ["worst", "swing_in"]
XN = ["swing", "swing_ratio", "r5", "r63", "r126", "r252", "high", "breadth", "vix", "dvix", "A1", "A2", "A3", "A5", "since_last", "last_result"]; MAC = ["A1", "A2", "A3", "A5"]
for c, b in (("net", 4), ("updown", 4), ("worst", 4), ("swing_in", 4)): T[c] = T[c].clip(-b, b)
# daily pay of each trade at 10% swing
rid, dd, pp = [], [], []; k = T.k * T.v * 21 ** .5
A = np.log1p(R.fillna(0)); A = {m: A[m].values for m in A}
for n, (m, e, x, v, kk) in enumerate(zip(T.m, T.e, T.x, T.v, k)):
    w = .10 / max(v * 252 ** .5, .02); r = np.expm1(A[m][e + 1:x + 1]) * w; r[0] -= kk * w; r[-1] -= kk * w; rid.append(np.full(len(r), n)); dd.append(np.arange(e + 1, x + 1)); pp.append(r)
rid, dd, pp = map(np.concatenate, (rid, dd, pp)); live = R.notna().sum(axis=1).clip(lower=20).values
def book(size): return pd.Series(np.bincount(dd, weights=pp * np.nan_to_num(size)[rid], minlength=N) / live, CAL)
def norm(b): s = (b ** 2).ewm(halflife=125, min_periods=100).mean() ** .5 * 252 ** .5; return (b * (.10 / s).clip(upper=200).shift(2))
def compare(size, a, b, seed=1):
    x, y = norm(book(size))[a:b].fillna(0).values, norm(book(np.ones(len(T))))[a:b].fillna(0).values; g = np.random.default_rng(seed); B = 63; i = g.integers(0, len(x) - B, (2000, len(x) // B + 1)); f = lambda z: z.mean(-1) / z.std(-1) * 252 ** .5
    X, Y_ = x[(i[..., None] + np.arange(B)).reshape(2000, -1)], y[(i[..., None] + np.arange(B)).reshape(2000, -1)]; d = f(x) - f(y); se = (f(X) - f(Y_)).std(); from scipy.stats import norm as nn
    return dict(sharpe=round(float(f(x)), 2), take_all=round(float(f(y)), 2), points=round(float(d * 10), 1), se=round(float(se * 10), 1), p=round(float(nn.sf(d / se)), 3))
def decide(f, past): lo, hi = np.nanquantile(past, [1 / 3, 2 / 3]); return np.where(f <= lo, 0., np.where(f > hi, 1.5, 1.))
yr = T.year.values; known = CAL[np.minimum(T.known.values, N - 1)].year.values
def forecast(target, cols, y0, y1, plant=0.):
    y = T[target].astype(float).values; F = np.full(len(T), np.nan); D = F.copy(); inf = T[cols].replace([np.inf, -np.inf], np.nan).values
    for Yr in range(y0, y1 + 1):
        tr = (known < Yr) & np.isfinite(y); te = yr == Yr; Xs = []
        for c in range(len(cols)): q = np.sort(inf[tr, c][np.isfinite(inf[tr, c])]); p = np.searchsorted(q, inf[:, c]) / max(len(q), 1) * 2 - 1; Xs.append(np.where(np.isfinite(inf[:, c]) & (len(q) > 50), p, 0.))
        X = np.stack(Xs, 1); Z = X[tr]; o = np.argsort(T.i.values[tr], kind="stable"); cut = int(.75 * len(o)); a, b = o[:cut], o[cut:]; mu = Z.mean(0); best = None
        def fit(ix, lam): G = Z[ix] - mu; t = y[tr][ix]; return np.linalg.solve(G.T @ G + lam * np.eye(G.shape[1]), G.T @ (t - t.mean())), t.mean()
        for lam in (1e2, 1e3, 1e4, 1e5): w, m0 = fit(a, lam); e = np.mean((y[tr][b] - m0 - (Z[b] - mu) @ w) ** 2); best = min(best or (9e9, 0), (e, lam))
        w, m0 = fit(o, best[1]); f = m0 + (X - mu) @ w; F[te] = f[te]; D[te] = decide(f[te], f[tr])
    return F, D
def ic(F, t, a, b): q = pd.DataFrame(dict(f=F, y=T[t], g=yr))[(yr >= a) & (yr <= b)].dropna(); return round(float(np.mean([g.f.corr(g.y, method="spearman") for _, g in q.groupby("g")])), 3), round(float(np.std([g.f.corr(g.y, method="spearman") for _, g in q.groupby("g")]) / q.g.nunique() ** .5), 3)
O = {}
if mode == "oracle":
    a, b = "2000-01-01", "2025-06-30"; g = np.random.default_rng(3); ok = (yr >= 2000)
    for t in PT + RT:
        y = T[t].astype(float).fillna(T[t].median()).values * (1 if t != "swing_in" else -1); z = pd.Series(y + 1e-9 * g.normal(size=len(y))).rank().values / (len(y) + 1); from scipy.stats import norm as nn; z = nn.ppf(z); row = {"perfect": compare(decide(z, z[ok]), a, b)["points"]}
        for rho in (.02, .05, .1, .2, .3, .5): row[f"link {rho}"] = round(float(np.mean([compare(decide(q := rho * z + (1 - rho ** 2) ** .5 * g.normal(size=len(z)), q[ok]), a, b)["points"] for _ in range(6)])), 2)
        L = [0, .02, .05, .1, .2, .3, .5]; V = [0] + [row[f"link {r}"] for r in L[1:]]; need = next((L[i - 1] + (1 - V[i - 1]) * (L[i] - L[i - 1]) / (V[i] - V[i - 1]) for i in range(1, 7) if V[i] >= 1), None); row["link needed for 1 point"] = None if need is None else round(need, 3)
        if need and t in ("direction", "profit", "goes_on", "reward"):   # as a hit rate: top half of forecasts against bottom half
            q = need * z + (1 - need ** 2) ** .5 * g.normal(size=len(z)); base = np.nanmean(T[t] > 0); row["hit rate in the upper half, against"] = [round(float(np.mean((T[t] > 0)[q > np.median(q)])), 3), round(float(base), 3)]
        O[t] = row; print(t, row, flush=True)
    b0 = norm(book(np.ones(len(T))))[a:b]; O["take all"] = stat(b0); print(O["take all"])
    keep = np.where(T.net > 0, 1., 0.); O["skip every losing trade"] = compare(keep, a, b); print(O["skip every losing trade"])
else:
    y0, y1, a, b = (2000, 2007, "2000-01-01", "2007-12-31") if mode == "first" else (2000, 2025, "2008-01-01", "2025-06-30"); store = {}
    for t in PT + RT:
        F, D = forecast(t, XN, y0, y1); store[t] = F; lo = int(a[:4])
        if t in RT: D = np.where(D == 0, 0, np.where(D == 1.5, 1.5, 1.)) if t == "worst" else np.where(D == 0, 1.5, np.where(D == 1.5, 0., 1.))
        store["D" + t] = D; row = dict(link=ic(F, t, lo, y1), link_with_net=ic(F, "net", lo, y1), money=compare(D, a, b)); q = pd.DataFrame(dict(f=F, y=T[t], n=T.net))[(yr >= lo) & (yr <= y1)].dropna(); g5 = pd.qcut(q.f.rank(method="first"), 5, labels=False); row["fifths_said"] = q.f.groupby(g5).mean().round(3).tolist(); row["fifths_got"] = q.y.groupby(g5).mean().round(3).tolist(); row["fifths_net_R"] = q.n.groupby(g5).mean().round(3).tolist(); q = q.sort_index(); base = pd.Series(T[t]).groupby(yr).mean(); row["r2_pct"] = round(float(100 * (1 - ((q.y - q.f) ** 2).sum() / ((q.y - q.y.mean()) ** 2).sum())), 2); O[t] = row; print(t, row, flush=True)
    Dr = (store["Dworst"] + store["Dswing_in"]) / 2; O["risk (both)"] = dict(money=compare(Dr, a, b)); inv = np.clip(1 / np.clip(store["swing_in"], .4, 2.5), .4, 2.); O["risk: size = 1 / forecast swing"] = dict(money=compare(np.where(np.isfinite(inv), inv, 1.), a, b)); print("risk both", O["risk (both)"], "1/swing", O["risk: size = 1 / forecast swing"])
    allp = np.nanmean([store["D" + t] for t in PT], axis=0); O["mean of the seven"] = dict(money=compare(allp, a, b)); print("mean of seven", O["mean of the seven"])
    pd.DataFrame(store).to_parquet(RUN + f"c3_{mode}_{s_}.parquet")
json.dump(O, open(f"../out/c3_{mode}{'_shares' if SH else ''}.json", "w"), indent=1, default=float)
