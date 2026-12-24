"""Scores the 8 primary tests, their neighbours, the split 'just less holding' and the five worst falls. usage: run.py"""
from cands import *; from cands import _cor, _mult
M = real(); C = rf(M); MB = mint(M); base = account(M, MB); EP = json.load(open(HERE + "/phase1/episodes.json"))["episodes"][:5]
def draws(n, b, c, B=2000):
    j = boot(len(b), B); a = scale(n.values, c.values, b.std() / n.std(), 0.); A, Q, R = a[j], b.values[j], c.values[j]; g = lambda X: 365 * (np.log1p(X).mean(1) - np.log1p(R).mean(1)) / mdd(X); return g(A) - g(Q), mdd(A) - mdd(Q)
def point(x, c): return 365 * float((np.log1p(x) - np.log1p(c)).mean() / mdd(x))
def more(d, n):
    b, c = base, C; z, f = draws(n, b, c); h = lambda q: .5 * q["wb"][np.repeat(M.days >= START, 4)].mean() + .5 * q["wg"][M.days >= START].mean(); k, k2 = n.std() / b.std(), h(d) / h(MB); m = lambda x: 100 * float(mdd(x)); t, t2 = m(scale(b, c, k, 0.)), m(scale(b, c, k2, 0.))
    a = pd.Series(scale(n, c, 1 / k, 0.), n.index); F = []
    for e in EP:
        l = np.log1p(a) - np.log1p(b); i = b.index; s, u, r = (pd.Timestamp(e[q]) for q in ("start", "bottom", "recovered")); F.append(dict(start=e["start"], mint_fall=e["fall"], saved_down=100 * float(l[(i >= s) & (i <= u)].sum()), missed_rebound=-100 * float(l[(i > u) & (i <= r)].sum()), raw_own_fall=100 * float(-np.expm1(np.log1p(n)[(i >= s) & (i <= u)].sum()))))
    return dict(rpf_se=float(z.std()), smallest_detectable=2.49 * float(z.std()), chance_better=float((z > 0).mean()), rpf_history=[point(a, c), point(b, c)], split=dict(own_fall=m(n), mint_fall=m(b), mint_resized_same_volatility=t, mint_resized_same_holding=t2, same_volatility_size=float(k), same_holding_size=float(k2), saved_by_holding_less=m(b) - t, saved_beyond=t - m(n)), five_falls=F)
# ---------------------------------------------------------------- second evidence, one market
def pan(f, kw={}, pair=True):
    def g(p, ppy, kind): sg, _ = panel_base(p, ppy, kind); v = np.r_[np.nan, p[1:] / p[:-1] - 1]; T = (TB if kind == "coin" else TG) / ppy ** .5; return dict(want=sg * S1(f(v), T))
    return g
def pan_cont(p, ppy, kind): sg, _ = panel_base(p, ppy, kind); v = ewsd(np.r_[np.nan, p[1:] / p[:-1] - 1]) * ppy ** .5; return dict(want=sg * .625 * (TB if kind == "coin" else TG) / np.maximum(v, 1e-6), band=.125, cap=9., brake=(.15 * .625, .5))
def pan_give(p, ppy, kind):
    sg, z = panel_base(p, ppy, kind); s = pd.Series(p); D = (1 - (s.shift(30) if kind == "coin" else s.rolling(140).mean()) / s).values; return dict(want=sg * np.where(D > 0, np.minimum(z, .10 / np.maximum(D, 1e-9)), z))
PP = panel(); LQ = {}
for k, (s, _, kd) in PP.items():
    if kd == "coin": x = hours(f"{RAW}/coins/{k[2:]}/*.zip"); LQ[len(s), float(s.iloc[-1])] = liq_mult(x, s.index + pd.Timedelta("1D"))
def pan_liq(p, ppy, kind): sg, z = panel_base(p, ppy, kind); return dict(want=sg * z * (LQ[len(p), float(p[-1])] if kind == "coin" else 1.))
PANEL = {"DOWNVOL": pan(semi), "MAXVOL": pan(big), "CONT": pan_cont, "LIQ": pan_liq, "GIVEBACK": pan_give}
# ---------------------------------------------------------------- second evidence, two-market accounts
@njit(cache=True)
def _pair(r, W, lag, cost, mode, D, floor, bdd):
    n = len(r); H = np.zeros((n + 2, 2)); h = np.zeros(2); eq = np.ones(2); pk = np.ones(2); A = P = 1.; o = np.zeros(n)
    for t in range(n):
        x = 0.
        for j in range(2):
            now = H[t, j]; x += .5 * now * r[t, j] - .5 * abs(now - (H[t - 1, j] if t else 0.)) * cost[j]
            if t: eq[j] *= 1 + h[j] * r[t, j]; pk[j] = max(pk[j], eq[j])
        o[t] = x; A *= 1 + x; P = max(P, A); m = _mult(1 - A / P, mode, D, floor)
        for j in range(2):
            w = min(W[t, j] * m * (.5 if eq[j] < (1 - bdd) * pk[j] else 1.), .85)
            if abs(w - h[j]) > .2 or (w == 0 and h[j] > 0): h[j] = w
            H[t + 1 + lag[j], j] = h[j]
    return o
def leg(p, ppy, kind):
    sg, z = panel_base(p.values, ppy, kind); v = ewsd(p.pct_change().values) * ppy ** .5; return pd.DataFrame(dict(r=p.pct_change(), w=np.nan_to_num(sg * z), v=v), p.index)
def pairs(kind):
    """name -> (index, returns, wishes, forecast volatilities, correlation, lags, costs)"""
    o = {}; L = {k: leg(*v) for k, v in PP.items()}; G = {k: L[k] for k in L if k.startswith("f_")}
    if kind == "coin_fund": Q = [(c, f) for c in L if c.startswith("c_") for f in G]
    elif kind == "ether_fund": Q = [("c_ETH", f) for f in G]
    else: N = [k for k in L if not k.startswith("c_")]; g = np.random.default_rng(1); Q = [tuple(g.choice(N, 2, replace=False)) for _ in range(60)]
    for a, b in Q:
        A, B = L[a], L[b]; j = A.index.intersection(B.index); q = pd.DataFrame(dict(x=PP[a][0].reindex(j).pct_change(), y=PP[b][0].reindex(j).pct_change())).fillna(0); rho = pd.Series(_cor(q.x.values, q.y.values, .5 ** (1 / 60)), j)
        if kind != "others": d = A.index; w = pd.DataFrame(dict(w=B.w, v=B.v)).reindex(d, method="ffill"); B = pd.DataFrame(dict(r=B.r.reindex(d).fillna(0), w=w.w, v=w.v), d); rho = rho.reindex(d, method="ffill")
        else: A, B = A.reindex(j), B.reindex(j); A["r"], B["r"] = q.x, q.y
        s = "2022-07-20" if kind == "coin_fund" else "2019-07-20" if kind == "ether_fund" else "2007"; k = A.index >= s; f = lambda c: np.nan_to_num(np.c_[A[c].values, B[c].values])[k]
        o[a, b] = (A.index[k], f("r"), f("w"), f("v"), np.nan_to_num(rho.values)[k], np.array([1, 1] if kind == "others" else [0, 1]), np.array([.0005, .0005] if kind == "others" else [.0015, .0005]))
    return o
def pair_test(P, rule, u, B=300):
    A, Q = {}, {}
    for k, (d, r, W, v, rho, lag, cost) in P.items():
        Q[k] = pd.Series(_pair(r, W, lag, cost, 0, .2, .5, .15), d); w = np.minimum(W, .85)
        if rule == "ACCT-VOL": a, b = (.5 * w * v).T; f = np.minimum(1, .15 * u / np.sqrt(np.maximum(a * a + b * b + 2 * rho * a * b, 1e-12))); x = _pair(r, W * f[:, None], lag, cost, 0, .2, .5, .15)
        else: x = _pair(r, W, lag, cost, 1 if rule == "CUSHION" else 2, (.20 if rule == "CUSHION" else .075) * u, .5, 9.)
        A[k] = pd.Series(x, d)
    A, Q = pd.DataFrame(A).fillna(0), pd.DataFrame(Q).fillna(0); ppy = 252 if u < 1 else 365; A = A * (Q.std() / A.std()); f = lambda X: X.mean(0) * ppy / np.maximum(mdd(X.T), .02); fa, fb = f(A.values), f(Q.values); z = np.array([(f(A.values[i]) - f(Q.values[i])).mean() for i in boot(len(A), B, 91)])
    return dict(accounts=A.shape[1], days=len(A), rpf_gain=float((fa - fb).mean()), se=float(z.std()), p=float((z <= 0).mean()), better_share=float((fa > fb).mean()), equal_vol_gain_pts=100 * ppy * float((A - Q).values.mean()), avg_fall_equal_vol=[100 * float(mdd(X.values.T).mean()) for X in (A, Q)])
if __name__ == "__main__":
    KS = {"others": .406, "ether_fund": 1., "coin_fund": 1.}; PR = {k: pairs(k) for k in KS}; os.makedirs("/tmp/work/risk/o", exist_ok=True)
    for n, f in CANDS.items():
        d = f(M); r = full(f, M); x = account(M, d); r |= more(d, x); r["neighbours"] = {}
        for k, g in NEIGH[n].items(): y = g(M); q = account(M, y); u = fair(q, base, C, B=1000); r["neighbours"][k] = {a: u[a] for a in ("rpf_gain", "p", "at_equal_return_fall", "at_fall_10", "equal_vol_gain_pts", "equal_vol_se")} | dict(own_fall=100 * float(mdd(q)), own_return=100 * float(cagr(q)), size_same_volatility=float(q.std() / base.std()))
        r["panel"] = panel_test(PANEL[n], PP, B=300) if n in PANEL else {k: pair_test(PR[k], n, u) for k, u in KS.items()}; json.dump(clean(r), open(f"/tmp/work/risk/o/{n}.json", "w"))
        F, S = r["fair"], r["split"]; print("##", n, "own", {k: round(r["metrics"][k], 2) for k in ("cagr", "vol", "sharpe", "maxdd")}, "hold", {k: round(v, 3) for k, v in r["avg_hold"].items()}); show({k: F[k] for k in F if k not in ("size_for_equal_return",)}); show(dict(se=r["rpf_se"], hist=r["rpf_history"], split=S, dc=r["double_cost"], late=r["late_6h"], turn=r["turnover"]["btc"])); show([[e["start"], e["mint_fall"], e["raw_own_fall"], e["saved_down"], e["missed_rebound"]] for e in r["five_falls"]])
        for k, v in r["neighbours"].items(): print("   ", k, end=" "); show([v[q] for q in ("rpf_gain", "p", "equal_vol_gain_pts", "own_fall", "own_return", "size_same_volatility")] + v["at_equal_return_fall"][:1])
        for k, v in r["panel"].items(): print("   panel", k, end=" "); show(v)
