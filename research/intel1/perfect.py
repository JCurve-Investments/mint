"""INTEL-1 part 2, perfect information. Diagnostic only: `y` arrays hold the future and never leave this file. usage: perfect.py btc|gold|straddle|dips|events"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "clones_v2"))
from v2 import *
import v2
I_ = os.path.dirname(os.path.abspath(__file__))
def save(n, o): json.dump(o, open(f"{I_}/out/{n}.json", "w"), indent=1, default=lambda v: round(float(v), 5)); print("##", n, json.dumps(o, default=lambda v: round(float(v), 3)), flush=True)
RHO = [0, .02, .05, .1, .15, .2, .3, .5, .7, 1.]; REP = 100; K_ = (.1, .25, .5, 1.)
def nrank(y): k = np.isfinite(y); o = np.zeros(len(y)); o[k] = st.norm.ppf((st.rankdata(y[k]) - .5) / k.sum()); return o
def noisy(z, rho, g, w, n=REP):
    """Truth z mixed with noise that is as sticky as a w-day outcome."""
    e = g.standard_normal((n, len(z) + w)); c = np.cumsum(e, 1); e = (c[:, w:] - c[:, :-w]) / w ** .5; return rho * z + (1 - rho ** 2) ** .5 * e[:, :len(z)]
@njit(cache=True)
def bk(r, W, on, cost, band):
    n, T = W.shape; o = np.zeros((n, T))
    for i in range(n):
        h = 0.; was = 0.
        for t in range(T):
            o[i, t] += h * r[t]; w = max(min(W[i, t], .85), -.85)
            if abs(w - h) > band or on[t] != was: o[i, t] -= cost * abs(w - h); h = w
            was = on[t]
    return o
def world(m):
    if m == "btc": c = partd.T.btcdays(); r = c.pct_change().fillna(0).values; on = (c > c.shift(30)).values.astype(float); tg, cost, A_, s0 = .4, .001, 365, "2018-01-01"
    else: c = yh("GLD").adj; r = c.pct_change().fillna(0).values; on = (c.rolling(50).mean() > c.rolling(200).mean()).values.astype(float); tg, cost, A_, s0 = .15, .0005, 252, "2008-01-01"
    v = K.vol(r[None])[0] + 1e-9; size = np.minimum(tg / A_ ** .5 / v, .85); size[:40] = 0; return c, r, on, v, size, cost, A_, c.index >= s0
def y_ahead(c, v, H): l = np.log(c.values); y = np.full(len(l), np.nan); y[:-H] = l[H:] - l[:-H]; return y / (v * H ** .5)
class Bench:
    def __init__(s, m): s.c, s.r, s.on, s.v, s.size, s.cost, s.A, s.k = world(m); s.b = bk(s.r, (s.on * s.size)[None], s.on, s.cost, .1)[0]; s.sd = s.b[s.k].std()
    def gain(s, W):
        """points a year at the book's risk, its spread over the repeats, and yearly information ratio of the difference"""
        x = bk(s.r, W, s.on, s.cost, .1)[:, s.k]; b = s.b[s.k]; sd = x.std(1); d = x * np.where(sd > 0, s.sd / np.maximum(sd, 1e-12), 1.)[:, None] - b; m = 100 * s.A * d.mean(1); return m.mean(), m.std(), (d.mean(1) / (d.std(1) + 1e-12)).mean() * s.A ** .5, x
    def sizing(s, x): return max(((*s.gain(s.on * s.size * np.clip(1 + g * x, 0, 2))[:3], g) for g in K_), key=lambda q: q[0])
    def own(s, x):
        a = bk(s.r, s.size * np.clip(x, -2, 2) / 2, np.zeros(len(s.r)), s.cost, .1)[:, s.k]; alone = 100 * s.A * a.mean(1).mean(); return (*max(((*s.gain(s.on * s.size + g * s.size * np.clip(x, -2, 2))[:3], g) for g in K_), key=lambda q: q[0]), alone)
def curve(B, z, w, how, tw=lambda x, g: x, seed=1):
    g = np.random.default_rng([95, seed]); O = {}
    for rho in RHO: q = getattr(B, how)(tw(noisy(z, rho, g, w), g)); O[rho] = [float(v) for v in q]
    return O
def targets(O, col=0):
    """Smallest link that reaches 0, +1, +3 points a year and a provable difference (2.49 over ten years)."""
    r = np.array(list(O)); f = np.array([v[col] for v in O.values()]); ir = np.array([v[2] for v in O.values()])
    def at(y, L):
        i = np.flatnonzero(y >= L)
        if not len(i): return None
        i = i[0]; return float(r[i]) if i == 0 else float(np.interp(L, [y[i - 1], y[i]], [r[i - 1], r[i]]))
    return dict(break_even=at(f, 0.), useful=at(f, 1.), meaningful=at(f, 3.), provable=at(ir, 2.49 / 10 ** .5))
def twists(z, v, k, rho, H):
    late = lambda d: (lambda x, g: np.c_[np.zeros((len(x), d)), x[:, :-d]]); wild = v > np.quantile(v[k], .9); big = z > np.quantile(z[k], .9); return {"as is": lambda x, g: x, "1 day late": late(1), "3 days late": late(3), "30% missing": lambda x, g: x * (g.random((len(x), x.shape[1] // H + 1)).repeat(H, 1)[:, :x.shape[1]] > .3), "wrong in the wildest 10%": lambda x, g: np.where(wild, -x, x), "wrong on the biggest 10% rises": lambda x, g: np.where(big, -np.abs(x), x)}
def book(m):
    B = Bench(m); k = B.k; O = dict(plain=dict(per_year=100 * B.A * B.b[k].mean(), risk=100 * B.sd * B.A ** .5, sharpe=B.b[k].mean() / B.sd * B.A ** .5)); H = 5; y = y_ahead(B.c, B.v, H); z = nrank(np.where(k, y, np.nan)); mom = K.past_ret(B.r[None], 50)[0] / (B.v * 50 ** .5); cor = lambda a, b, w=None: float(st.spearmanr(a[w], b[w], nan_policy="omit")[0]); on = k & (B.on > 0)
    for how in ("sizing", "own"): C = curve(B, z, H, how); O[f"direction 5 days, {how}"] = dict(curve=C, targets=targets(C)); O[f"direction 5 days, {how}, twisted at link .3"] = {n: [float(q) for q in getattr(B, how)(t(noisy(z, .3, np.random.default_rng(5), H), np.random.default_rng(6)))][0] for n, t in twists(z, B.v, k, .3, H).items()}
    O["today, direction"] = dict(trend_on_all_days=cor(B.on, y, k), strength_all_days=cor(mom, y, k), strength_on_trend_days=cor(mom, y, on))
    a = nrank(np.where(k, np.abs(y), np.nan)); up, dn = curve(B, a, H, "sizing", seed=2), curve(B, -a, H, "sizing", seed=3); O["size of move 5 days, bigger bets on big moves"] = dict(curve=up, targets=targets(up)); O["size of move 5 days, smaller bets on big moves"] = dict(curve=dn, targets=targets(dn))
    for H2 in (5, 21):                                                               # sizing by future volatility
        q = pd.Series(B.r ** 2); fv = np.sqrt(q.rolling(H2).mean().shift(-H2)).ffill().values + 1e-9; C = {}
        g = np.random.default_rng([95, 7])
        for lam in (0, .25, .5, .75, 1.): f = np.exp(lam * np.log(fv) + (1 - lam) * np.log(B.v)); s = np.minimum(np.sqrt(np.mean((B.size * B.v)[k] ** 2)) / f, .85); W = (B.on * s)[None]; C[lam] = [float(v) for v in B.gain(W)[:3]] + [cor(f, fv, k)]
        O[f"future volatility {H2} days"] = dict(share_of_truth_gain_and_link=C)
    e = np.flatnonzero(np.diff(np.r_[0, B.on]) == 1); x = np.flatnonzero(np.diff(np.r_[B.on, 0]) == -1); e, x = e[:len(x)], x[:len(e)]; keep = B.k[e]; e, x = e[keep], x[keep]; p = B.c.values; L = np.minimum(x + 1, len(p) - 1); res = np.log(p[L] / p[e]); yy = res / B.v[e]; O["trades"] = dict(n=len(e), losers=float((res < 0).mean()), best5_share=float(np.sort(res)[-5:].sum() / res.sum())); zt = nrank(yy); lose = res < 0; bigw = yy > np.quantile(yy, .9); g = np.random.default_rng([95, 9]); idx = np.zeros(len(p), int) - 1
    for i in range(len(e)): idx[e[i]:x[i] + 1] = i
    def spread(M): return np.where(idx >= 0, M[:, idx], 1.)                          # a value for each trade, over its days
    def trades_curve(kind):
        C = {}
        for rho in RHO:
            s = rho * zt + (1 - rho ** 2) ** .5 * g.standard_normal((REP, len(zt))); auc = np.mean([st.mannwhitneyu(q[~lose] if kind == "avoid" else q[bigw], q[lose] if kind == "avoid" else q[~bigw]).statistic / ((lose.sum() * (~lose).sum()) if kind == "avoid" else bigw.sum() * (~bigw).sum()) for q in s]); best = None
            for c in ((0., .1, .2, .3, .45) if kind == "avoid" else K_):
                M = (s >= np.quantile(s, c, axis=1, keepdims=True)) * 1. if kind == "avoid" else np.clip(1 + c * s, 0, 2); q = B.gain(B.on * B.size * spread(M))[:3]; best = (*q, c, auc) if best is None or q[0] > best[0] else best
            C[rho] = [float(v) for v in best]
        return C
    for kind, nm in (("avoid", "skip losing trades"), ("grow", "bigger bets on big winners")): C = trades_curve(kind); T_ = targets(C); r_ = list(C); O[nm] = dict(curve=C, targets=T_, targets_as_auc={a: None if b is None else float(np.interp(b, r_, [v[4] for v in C.values()])) for a, b in T_.items()})
    G = {}
    for good in (1., .9, .8, .7, .6):                                                # share of winners kept against share of losers skipped
        for bad in (0., .3, .5, .7, 1.): u = g.random((REP, len(e))); M = np.where(lose, u > bad, u < good) * 1.; G[f"keeps {good:.0%} of winners, skips {bad:.0%} of losers"] = float(B.gain(B.on * B.size * spread(M))[0])
    O["skip losing trades, grid"] = G; M = np.where(lose, 0., 1.)[None]; O["perfect skip"] = float(B.gain(B.on * B.size * spread(M))[0]); O["perfect skip, but loses the 3 biggest winners"] = float(B.gain(B.on * B.size * spread(np.where(np.arange(len(e)) >= 0, np.where(np.isin(np.arange(len(e)), np.argsort(res)[-3:]), 0., np.where(lose, 0., 1.)), 1.)[None]))[0]); O["perfect skip, 5 days late"] = float(B.gain(B.on * B.size * np.where((idx >= 0) & (np.arange(len(p)) - e[np.maximum(idx, 0)] < 5), 1., spread(M)))[0]); save(f"perfect_{m}", O)
def straddle():
    d = pd.read_csv(f"{RAW}/btc_atm_iv_1d.csv", index_col=0, parse_dates=True); d = d[(d.index >= "2020-01-01") & (d.index < END - 5 * D)]; import faster; c = pd.Series(faster.m1("BTC")[3], pd.date_range(faster.E0, periods=faster.N1, freq="min")); h = d.iloc[:, 1]; p0 = c.reindex(d.index).values; t1 = d.index + pd.to_timedelta(h, unit="h"); p1 = c.reindex(t1).values; pr = .7979 * d.iloc[:, 0].values * np.sqrt(h.values / 8760); mv = np.abs(p1 / p0 - 1); ok = np.isfinite(mv + pr) & (h.values <= 32); d, pr, mv = d[ok], pr[ok], mv[ok]; dc = partd.T.btcdays(); v = pd.Series(K.vol(dc.pct_change().fillna(0).values[None])[0], dc.index + D); vf = v.reindex(d.index).values * np.sqrt(h.values[ok] / 24) * .7979; y = np.log(mv / pr + .02); z = nrank(y); buy, sell = mv - pr * 1.03 - .0003, pr * .97 - mv - .0003; g = np.random.default_rng([95, 11]); C = {}; q = lambda r: (36500 / 365 * 0 + float(r.mean() / r.std() * 365 ** .5))
    for rho in RHO:
        S = []; F_ = []
        for _ in range(60):
            x = rho * z + (1 - rho ** 2) ** .5 * g.standard_normal(len(z)); b = min((( -q(np.where(x > hi, buy, np.where(x < lo, sell, 0.)) ), hi, lo) for hi in (.0, .5, 1., 1.5) for lo in (-1.5, -1., -.5, 0., .5) if lo <= hi)); S.append(-b[0]); r = np.where(x > b[1], buy, np.where(x < b[2], sell, 0.)); F_.append(100 * 365 * r.mean())
        C[rho] = [np.mean(S), np.mean(F_)]
    O = dict(days=len(z), average_premium_pct=100 * pr.mean(), average_move_pct=100 * mv.mean(), always_buy=[q(buy), 36500 * buy.mean()], always_sell=[q(sell), 36500 * sell.mean()], sharpe_and_yearly_pct_of_notional=C, today_link=float(st.spearmanr(vf / pr, y)[0])); r = np.array(RHO); s = np.array([C[a][0] for a in RHO]); O["link_for_sharpe"] = {L: float(np.interp(L, s, r)) for L in (.5, .8, 1.)}; x = nrank(vf / pr); O["today_rule"] = q(np.where(x > 1, buy, np.where(x < -.5, sell, 0.))); save("perfect_straddle", O)
def dips():
    import dips as Dp
    O_ = Dp.full(); d = O_["used"].sort_values("d").reset_index(drop=True); O_["used"] = d; d = d[d.d >= "2008"].copy(); P, _ = Dp.walk(O_, "used", Dp.SETS["all"]); P = P.reindex(d.index); from sklearn.metrics import roc_auc_score as auc; wk = d.d.dt.to_period("W"); z = nrank(d.y.values); g = np.random.default_rng([95, 13]); n = d.m.nunique(); W = lambda r: pd.Series(r, d.d.values).groupby(pd.Grouper(freq="W")).sum() / n; b = W(d.res.values); C = {}
    code, u = pd.factorize(wk); ec = pd.Series(d.y.values).groupby(code).mean(); 
    for rho in RHO:
        best = None; X = [rho * z + (1 - rho ** 2) ** .5 * (.7 ** .5 * g.standard_normal(len(u))[code] + .3 ** .5 * g.standard_normal(len(z))) for _ in range(40)]; a = np.mean([auc(d.res > 0, x) for x in X])
        for c in (0., .1, .2, .35, .5):
            G, R = [], []
            for x in X: r = W(d.res.values * (x >= np.quantile(x, c))); e = r * b.std() / r.std() - b; G.append(5200 * e.mean()); R.append(e.mean() / (e.std() + 1e-12) * 52 ** .5)
            if best is None or np.mean(G) > best[0]: best = [np.mean(G), np.std(G), np.mean(R), c, a]
        C[rho] = [float(v) for v in best]
    T_ = targets(C); r_ = list(C); O = dict(plain=dict(per_year=5200 * b.mean(), sharpe=sh(b, 52), dips=len(d), good=float((d.res > 0).mean())), curve=C, targets=T_, targets_as_auc={a: None if x is None else float(np.interp(x, r_, [v[4] for v in C.values()])) for a, x in T_.items()}, today_auc_practice=float(auc(d.res > 0, P)), today_link=float(st.spearmanr(P, d.y)[0]))
    for k in ("funds", "shares"): O_[k] = O_[k].sort_values("d").reset_index(drop=True); q, _ = Dp.walk(O_, k, Dp.SETS["all"]); w = q.notna(); O[f"today_auc_{k}"] = float(auc(O_[k].res[w] > 0, q[w]))
    save("perfect_dips", O)
def events():
    p = px6(); E = partb.releases(); E = E[(E >= "2018-01-01") & (E < END - 3 * D)]; import faster; c = pd.Series(faster.m1("BTC")[3], pd.date_range(faster.E0, periods=faster.N1, freq="min")); E = E[E > faster.E0 + 40 * D]; a = c.reindex(E + pd.Timedelta(minutes=5)).values; O = {}; g = np.random.default_rng([95, 15]); B = Bench("btc"); b = pd.Series(B.b, B.c.index)[E[0].normalize():"2025-06-30"]; yrs = (E[-1] - E[0]).days / 365
    for H in (1, 4, 24):
        e = c.reindex(E + pd.Timedelta(hours=H)).values; y = e / a - 1; z = nrank(y); C = {}
        for rho in RHO:
            S = []
            for _ in range(REP): x = rho * z + (1 - rho ** 2) ** .5 * g.standard_normal(len(z)); S.append(np.clip(x, -2, 2) / 2 * y - .0012 * np.abs(np.clip(x, -2, 2)) / 2)
            S = np.array(S); per = 100 * S.sum(1) / yrs; ir = S.mean(1) / S.std(1) * (len(E) / yrs) ** .5; best = None
            for w in (.25, .5, 1., 2.):
                G = []
                for s in S[:30]: x = b.add(pd.Series(w * s, E.normalize()).groupby(level=0).sum(), fill_value=0); G.append(36500 * (x * b.std() / x.std() - b).mean())
                best = [np.mean(G), np.std(G), ir.mean(), w, per.mean()] if best is None or np.mean(G) > best[0] else best
            C[rho] = [float(v) for v in best]
        O[f"next {H} hours"] = dict(events=len(E), per_year=len(E) / yrs, usual_move_pct=100 * float(np.nanmedian(np.abs(y))), curve=C, targets=targets(C)); first = c.reindex(E + pd.Timedelta(minutes=5)).values / c.reindex(E - pd.Timedelta(minutes=1)).values - 1; O[f"next {H} hours"]["today_link_first_reaction"] = float(st.spearmanr(first, y)[0])
    save("perfect_events", O)
if __name__ == "__main__": a = sys.argv[1]; book(a) if a in ("btc", "gold") else globals()[a]()
