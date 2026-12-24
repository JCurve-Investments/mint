"""GRAND-1 phases 0, 2 and 3: requirements, oracles, return against worst fall, yearly re-chosen mix. Rules in PREREG.md."""
import sys, json; sys.path.insert(0, "/home/user/w/dd/research/dd"); from dd import *
OUT = "/home/user/w/r/research/grand/frontier/"; Y = 365; O = {}
M = real(.03); MA = real("actual"); c = rf(M); mt = mint(M); W0 = M.books.copy(); m3 = account(M, mt); ma = account(MA, mt)
I = pd.read_parquet("income.parquet"); inc = I.r["2020":]; A20 = slice("2020", None)
q = lambda x, a=None: {k: round(float(v), 2) for k, v in metrics(x[a:], c.reindex(x[a:].index)).items() if k in ("cagr", "vol", "sharpe", "sharpe_over_cash", "sortino", "maxdd", "calmar", "longest_underwater_days")}
def yrs(x): return {int(y): round(100 * float((1 + g).prod() - 1), 1) for y, g in x.groupby(x.index.year)}
def roll(x): z = np.log1p(x).rolling(365).sum().dropna(); r = np.expm1(z); mo = (1 + x).groupby(x.index.to_period("M")).prod() - 1; return dict(share_12m_above_30=float((r >= .3).mean()), share_12m_above_0=float((r > 0).mean()), worst_12m=100 * float(r.min()), months_up=float((mo > 0).mean()))
O["mint"] = {n: dict(all=q(x), since2020=q(x, "2020"), years=yrs(x), roll=roll(x)) for n, x in (("3% funding", m3), ("Binance funding", ma))}
# 6-hour fall of MINT since 2020: same account, marked every 6 hours
d = np.cumprod(1 + (.5 * mt["wb"] * M.r6 + np.repeat((m3.reindex(M.days).fillna(0) - (.5 * pd.Series(mt["wb"] * M.r6).groupby(np.arange(4 * M.n) // 4).sum()).values) / 4, 4).values)); s = np.repeat(M.days >= "2020", 4); e = d[s]; O["mint"]["fall_6h_marks_since2020"] = 100 * float((1 - e / np.maximum.accumulate(e)).max())
# concentration
def trades(w, p): on = np.r_[0, w > 0, 0].astype(int); a, b = np.flatnonzero(np.diff(on) == 1), np.flatnonzero(np.diff(on) == -1); return a, np.minimum(b, len(p) - 1)
# ---- oracles
px = M.p6; T = [trades(W0[h], px) for h in range(4)]; sb = np.nan_to_num(btc_vol(M), nan=.04)
def pnl(h, a, b): i = np.arange(a, b); return (W0[h][i] * M.r6[i]).sum() - .0016 * W0[h][a:b].max()
P = [np.array([pnl(h, a, b) for a, b in zip(*T[h])]) for h in range(4)]; O["trades"] = dict(per_book=[len(z) for z in P], won=float(np.mean(np.concatenate(P) > 0)), big5_share=[float(np.sort(z)[-5:].sum() / z.sum()) for z in P])
def acc(W, mult=1.): x = account(M, dict(wb=W.mean(0), wg=mt["wg"]), mult=mult); return q(x, "2020") | dict(all_cagr=round(100 * float(cagr(x)), 2), all_fall=round(100 * float(mdd(x)), 2))
def skip(acc_, rng):
    W = W0.copy(); right = rng.random(4 * M.n // 40 + 1) < acc_                     # one judgement per 10-day window, shared by the four books: a real reader errs on all four together
    for h in range(4):
        for a, b, z in zip(*T[h], P[h]):
            says_bad = (z <= 0) if right[a // 40] else (z > 0)
            if says_bad: W[h][a:b] = 0
    return W
g = np.random.default_rng(5); O["oracle"] = dict(mint=acc(W0), no_costs=acc(W0, 0.), skip_all_losers=acc(skip(1., g)))
for a in (.5, .6, .7, .8, .9): z = [acc(skip(a, g)) for _ in range(25)]; O["oracle"][f"skip_reader_{int(100*a)}pct"] = {k: float(np.median([v[k] for v in z])) for k in z[0]}
W = W0.copy()
for h in range(4):
    for a, b in zip(*T[h]): k = a + int(np.argmax(px[a:b + 1])); W[h][k:b] = 0
O["oracle"]["exit_at_best_price"] = acc(W)
r6 = pd.Series(M.r6); fv = (r6 ** 2)[::-1].rolling(80, min_periods=20).mean()[::-1].values ** .5 * 2; fv = np.where(np.isfinite(fv), fv, .04); w = btc_hold(M, size=np.minimum(.4 / (fv * Y ** .5), 1)); O["oracle"]["perfect_volatility"] = acc(M.books.copy())
up = np.zeros(4 * M.n); mo = pd.Series(M.days.to_period("M")); b0 = px[:-1][::4]; mr = pd.Series(b0).groupby(mo.values).agg(["first"]).iloc[:, 0]; nx = mr.shift(-1).fillna(px[-1]); good = (nx > mr).reindex(mo.values).values; O["oracle"]["perfect_month_direction_long_only"] = acc(np.repeat(np.minimum(.4 / (sb * Y ** .5), .85)[None] * np.repeat(good, 4)[None], 4, 0)); O["oracle"]["skip_trend_in_falling_months"] = acc(W0 * np.repeat(good, 4)[None])
# ---- Sharpe needed: normal days, yearly return R with typical (median) fall under X
def need(R, X, T_, n=1500, cash=.03, seed=3):
    Z = np.random.default_rng(seed).standard_normal((n, int(T_ * Y))).astype(np.float32); Z -= 0
    def fall(S):
        lo, hi = .001, 2.
        for _ in range(30): v = (lo + hi) / 2; lo, hi = (v, hi) if S * v - v * v / 2 < np.log1p(R) - np.log1p(cash) else (lo, v)     # smallest risk that earns R
        x = np.log1p(cash) / Y + (S * v - v * v / 2) / Y + v / Y ** .5 * Z; e = np.cumsum(x, 1); return float(np.median(1 - np.exp((e - np.maximum(np.maximum.accumulate(e, 1), 0)).min(1)))), v
    a, b = .5, 14.
    while b - a > .05:
        m = (a + b) / 2; v2 = fall(m) if m * m / 2 > np.log1p(R) - np.log1p(cash) else (1., 0); a, b = (m, b) if v2[0] > X else (a, m)
    return dict(sharpe=b, vol=100 * fall(b)[1])
O["need"] = {f"{int(100*R)}% / <{100*X:g}% / {T_}y": need(R, X, T_) for R, X in ((.3, .01), (.3, .03), (.3, .05), (.3, .10), (.25, .05), (.25, .10)) for T_ in (5.5, 10)}
s0 = O["mint"]["3% funding"]["since2020"]["sharpe_over_cash"]
for v in O["need"].values(): v["extra_unrelated_streams_of_0.5"] = max(0, (v["sharpe"] ** 2 - s0 ** 2) / .25)
# ---- frontier: MINT at size k, rest in the income book or in T-bills. No borrowing for k <= 1.
C = c["2020":]; B = m3["2020":]; inc = inc.reindex(B.index); O["income_links"] = dict(daily_with_mint=float(np.corrcoef(inc, B)[0, 1]), monthly_with_mint=float(np.corrcoef(*[(z.groupby(z.index.to_period("M")).sum()) for z in (inc, B)])[0, 1]))
mix = {"T-bills": C, "income book": inc}; K = np.round(np.arange(0, 1.01, .02), 2); O["mixes"] = {}
for n, r in mix.items(): O["mixes"][n] = {str(k): q(k * B + (1 - k) * r) | dict(years=yrs(k * B + (1 - k) * r)) for k in (0, .02, .05, .1, .2, .3, .4, .5, .6, .7, .8, 1.)}
O["frontier_hindsight"] = {n: {f"<{100*x:g}%": max(((q(k * B + (1 - k) * r)["cagr"], float(k), q(k * B + (1 - k) * r)["maxdd"]) for k in K if mdd(k * B + (1 - k) * r) < x), default=None) for x in (.01, .03, .05, .10)} for n, r in mix.items()}
O["frontier_since2022"] = {n: {f"<{100*x:g}%": max(((q((k * B + (1 - k) * r)["2022":])["cagr"], float(k)) for k in K if mdd((k * B + (1 - k) * r)["2022":]) < x), default=None) for x in (.01, .03, .05, .10)} for n, r in mix.items()}
hon = {}
for n, r in mix.items():
    hon[n] = {}
    for x in (.01, .03, .05, .10):
        pc = []; ks = []
        for y in range(2021, 2026): k = max([k for k in K if mdd((k * B + (1 - k) * r)[:str(y - 1)]) < x], default=0.); ks.append(float(k)); pc.append((k * B + (1 - k) * r)[str(y)])
        z = pd.concat(pc); hon[n][f"<{100*x:g}%"] = dict(sizes=ks, ret=100 * float(cagr(z)), fall=100 * float(mdd(z)), years=yrs(z), tbills=100 * float(cagr(C["2021":])))
O["frontier_yearly_choice"] = hon
json.dump(clean(O), open(OUT + "frontier.json", "w"), indent=1); pd.DataFrame(dict(mint=m3, mint_actual=ma, cash=c, inc=inc)).to_parquet("series.parquet")
for k in ("mint", "trades", "oracle", "need", "income_links", "frontier_hindsight", "frontier_since2022", "frontier_yearly_choice"): print("##", k, json.dumps(clean(O[k])))
print(json.dumps(clean({n: {k: {j: v[j] for j in ("cagr", "maxdd", "sharpe_over_cash", "years")} for k, v in z.items()} for n, z in O["mixes"].items()})))
