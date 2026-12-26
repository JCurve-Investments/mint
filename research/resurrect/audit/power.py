"""RESURRECT-1 audit: power. No-skill changes drawn at random on the real system; what error does each kind of test carry, and what could it have seen?"""
from aud import *
from scipy.signal import lfilter
ND = 200; GAINS = (.5, 1, 2, 3, 5, 10, 20)


def changes(w, t):
    """name -> function(random) -> daily money of the changed book (only noise decides the change)."""
    nT = len(t.res); nd = len(w.px); K = np.arange(w.h.shape[0]); clip = lambda x: np.clip(x, 0, 2); step = 4 if w.scope != "gold" else 1
    def overlay(tau, k): return lambda g: w.mult(clip(1 + k * ar(g, nd, tau)))
    def skip(q): return lambda g: t.run((g.random(nT) >= q) * 1.)
    def size(k): return lambda g: t.run(clip(1 + k * g.standard_normal(nT)))
    def early(share):
        """A stop that fires at random moments, without knowing how long the trade would last; about `share` of holding time is given up."""
        L = (t.end - t.start + 1)[t.use]; lo, hi = 1., 1e6
        for _ in range(60): tau = (lo * hi) ** .5; q = 1 - (tau * (1 - np.exp(-L / tau))).sum() / L.sum(); lo, hi = (tau, hi) if q > share else (lo, tau)
        def f(g): cut = t.start + 1 + g.exponential(tau, nT); return w.run(np.where((t.idx >= 0) & (K[:, None] >= cut[np.maximum(t.idx, 0)]), 0., w.h))
        return f
    def late(days):
        def f(g): d = g.integers(0, days * step + 1, nT); return w.run(np.where((t.idx >= 0) & (K[:, None] < (t.start + d)[np.maximum(t.idx, 0)]), 0., w.h))
        return f
    def stream(q, c=0.):
        def f(g): z = g.standard_t(4, len(w.b0)); z = (z - 0 * z.mean()) / 2 ** .5; b = (w.b0 - w.base.mean()) / w.sd; z = c * b + (1 - c * c) ** .5 * z; return (1 - q) * w.b0 + q * w.sd * z
        return f
    def fills(g): dH = np.abs(np.diff(np.r_[np.zeros((1, w.h.shape[1])), w.h], axis=0)).mean(1); e = dH * g.standard_normal(len(dH)) * (.006 if step == 4 else .004); k = (w.di >= 0) & (w.di < w.n); return w.b0 + w.wt * np.bincount(w.di[k], e[k], w.n)[:w.n]
    def delay(g): d = g.integers(1, 5 if step == 4 else 2); X = np.r_[np.repeat(w.h[:1], d, 0), w.h[:len(w.h) - d]] if d else w.h; m = np.repeat(g.random(len(X) // 20 + 1) < .5, 20)[:len(X)][:, None]; return w.b0 + w.wt * (book(np.ascontiguousarray(np.where(m, X, w.h)), np.zeros_like(w.h), w.r, w.di, w.n, w.cost, 0., w.lag, w.fin) - book(w.h, np.zeros_like(w.h), w.r, w.di, w.n, w.cost, 0., w.lag, w.fin))
    def ownbet(tau, k): return lambda g: w.own(k * np.clip(ar(g, nd, tau), -2, 2) / 2)
    return {"size at each trade, +-25%": size(.25), "size at each trade, +-50%": size(.5), "daily size overlay, 5-day clue, +-25%": overlay(5, .25), "daily size overlay, 21-day clue, +-50%": overlay(21, .5), "filter, skips 20% of trades": skip(.2), "filter, skips 33%": skip(1 / 3), "filter, skips 50%": skip(.5), "stop or early exit, 15% of days given up": early(.15), "stop or early exit, 30%": early(.3), "later entry, 0-5 days": late(5), "own direction bet, 5-day clue, quarter size": ownbet(5, .5), "own direction bet, 5-day clue, full size": ownbet(5, 2), "new income stream, 10% of risk": stream(.1), "new income stream, 20% of risk": stream(.2), "new income stream, 25% of risk": stream(.25), "cheaper or dearer fills": fills, "orders up to a day late": delay}


def table(w, t):
    O = {}; X = {}; yrs = len(w.base) / w.ppy
    for n, f in changes(w, t).items():
        D_ = [f(np.random.default_rng([31, i]))[w.k] for i in range(ND)]; R = np.array([fast_se(w.base, x, w.ppy) for x in D_]); se = float(np.median(R[:, 1])); sp = float(R[:, 0].std()); use = max(se, sp) if max(se, sp) > 1.25 * min(se, sp) else se
        # a clue-free twin removes the average effect of holding less, so centre the draws before the false-alarm check
        O[n] = dict(error_blocks=se, error_draws=sp, error=use, average_gain_of_useless=float(R[:, 0].mean()), false_alarm=float((R[:, 2] < .05).mean()), false_alarm_centred=float((R[:, 0] - R[:, 0].mean() > 1.645 * R[:, 1]).mean()), average_z_of_useless=float((R[:, 0] / R[:, 1]).mean()), years=yrs, smallest_visible=2.49 * use, power={g: {f"{a}": C.power(g, use, al) for a, al in (("5%", .05), ("20 tests", .05 / 20), ("300 tests", .05 / 300))} for g in GAINS}, forward={g: {y: C.power(g, use * (yrs / y) ** .5) for y in (1, 3, 10)} for g in GAINS}, years_for_80={g: C.years_needed(g, use, yrs) for g in GAINS}); X[n] = D_
    return O, X
def planted(w, X, name, add=3.):
    """Check of the formula: useless changes shifted so that their average is +3 points a year; share found at 5%. The draws keep their own luck."""
    Y = [x * w.sd / x.std() for x in X[name]]; m = np.mean([100 * w.ppy * (y - w.base).mean() for y in Y]); e = np.array([fast_se(w.base, y + (add - m) / 100 / w.ppy, w.ppy) for y in Y]); return dict(found=float((e[:, 2] < .05).mean()), formula=float(np.mean([C.power(add, s) for s in e[:, 1]])))
def many_tries(w, X):
    """Best of N useless tries. Draws of every kind; pick at random, keep the best."""
    names = list(X); A = [x for n in names for x in X[n]]; h = len(w.base) // 2; b = w.base; full = np.array([fast_se(b, x, w.ppy) for x in A]); full = np.c_[full, st.norm.sf(full[:, 0] / full[:, 1])]; a = np.array([fast_se(b[:h], x[:h], w.ppy) for x in A]); c = np.array([fast_se(b[h:2 * h], x[h:2 * h], w.ppy) for x in A]); g = np.random.default_rng(8); O = {}
    ok = np.array([i for i in range(len(A)) if "fills" not in names[i // ND] and "late" not in names[i // ND].split()[-1]])
    for N in (1, 5, 20, 50, 100, 300):
        R = []
        for _ in range(3000): i = g.choice(ok, N, False); j = i[np.argmax(full[i, 0])]; k = i[np.argmax(a[i, 0])]; q = i[np.argmin(full[i, 2])]; R.append((full[j, 0], full[j, 0] >= 1, full[j, 2] < .05, full[q, 2] < .05, full[i, 3].min() < .05 / N, a[k, 0], c[k, 0], c[k, 2] < .05, c[k, 0] > 0, full[j, 0] >= 1 and full[j, 2] < .05))
        m = np.mean(R, 0); O[N] = dict(zip(["best_gain", "best_at_least_1_point", "best_has_p_below_5pct", "any_p_below_5pct", "any_passes_Holm", "practice_gain_of_chosen", "exam_gain_of_chosen", "chosen_passes_exam_5pct", "chosen_positive_in_exam", "best_is_1_point_and_p5"], map(float, m)))
    return O
def rank_corr(a, B): ra = st.rankdata(a); ra = (ra - ra.mean()) / ra.std(); R = np.apply_along_axis(st.rankdata, 1, B); R = (R - R.mean(1, keepdims=True)) / R.std(1, keepdims=True); return R @ ra / len(ra)


def link_for(curve, pts):
    r = np.array([float(k) for k in curve]); v = np.array([curve[k]["gain"] for k in curve]); i = np.flatnonzero(v >= pts); return float(np.interp(pts, [v[i[0] - 1], v[i[0]]], [r[i[0] - 1], r[i[0]]])) if len(i) and i[0] > 0 else None
def forecasts(w, t, curves):
    """Rank links of useless clues with the real outcomes; and the chance to see a link that is worth so many points."""
    O = {}; k0 = w.in_window(); B = 400; g = np.random.default_rng(12)
    for name, d, tau, cv in (("link, next day, quick clue", 1, .5, "1 day"), ("link, next day, 21-day clue", 1, 21, "1 day"), ("link, next 5 days, 5-day clue", 5, 5, "5 day"), ("link, next 5 days, 21-day clue", 5, 21, "5 day")):
        y = w.ahead(d); k = k0 & np.isfinite(y); r = rank_corr(y[k], np.array([ar(g, len(y), tau)[k] for _ in range(B)])); se = float(r.std()); lk = {p: link_for(curves[cv], p) for p in GAINS}; O[name] = dict(n=int(k.sum()), error=se, independent_n=1 / se ** 2, smallest_visible=2.49 * se, link_worth=lk, power={p: {a: C.power(v, se, al) for a, al in (("5%", .05), ("20 tests", .0025), ("300 tests", .05 / 300))} if v else None for p, v in lk.items()}, forward={p: {q: C.power(v, se * (len(w.base) / w.ppy / q) ** .5) for q in (1, 3, 10)} if v else None for p, v in lk.items()})
    y = t.y[t.use]; r = rank_corr(y, g.standard_normal((B, len(y)))); se = float(r.std()); lk = {p: link_for(curves["trade"], p) for p in GAINS}; O["link with each trade's result"] = dict(n=len(y), error=se, independent_n=1 / se ** 2, smallest_visible=2.49 * se, link_worth=lk, power={p: {a: C.power(v, se, al) for a, al in (("5%", .05), ("20 tests", .0025), ("300 tests", .05 / 300))} if v else None for p, v in lk.items()})
    n1 = int((t.res[t.use] < 0).sum()); n = len(y); b1 = max(1, round(.1 * n)); O["AUC error"] = {"winners against losers": float(((n + 1) / 12 / n1 / (n - n1)) ** .5), "top 10% against the rest": float(((n + 1) / 12 / b1 / (n - b1)) ** .5)}
    # variance: useless and useful changes of today's volatility estimate, 5 days ahead
    r = np.r_[0, w.px[1:] / w.px[:-1] - 1]; fv = pd.Series(r ** 2).rolling(5).mean().shift(-5 - (w.lag - 1)).values; k = k0 & np.isfinite(fv) & (fv > 0); L = lambda f: fv[k] / f[k] - np.log(fv[k] / f[k]) - 1; cal = (fv[k] / w.v[k] ** 2).mean(); b = L(w.v ** 2 * cal); D_ = []
    for i in range(100): f = w.v ** 2 * np.exp(.4 * ar(g, len(w.v), 10)); f *= (fv[k] / f[k]).mean(); D_.append(b - L(f))
    se = np.array([C.mean_test(x, ppy=1, B=1000)["se"] / 100 for x in D_]); e = float(np.median(se)); base = float(b.mean()); O["variance loss, 5 days"] = dict(loss_today=base, error=e, error_as_share_of_loss=e / base, smallest_visible_share=2.49 * e / base, power_for_share={s: C.power(s * base, e) for s in (.01, .02, .05, .1, .2)}); return O


def markets():
    """Weekly returns of many markets, cross-correlation, and the error of a pooled 5-day link of clues that co-move like the markets."""
    b1 = ["6AF", "6BF", "6EF", "6JF", "CLF", "CTF", "ESF", "GCF", "HGF", "HOF", "KCF", "LEF", "NGF", "NQF", "SBF", "SIF", "ZBF", "ZCF", "ZNF", "ZSF", "ZWF"]
    def rd_(s): a = pd.read_csv(f"{C.RAW}/b1/{s}.csv", index_col=0, parse_dates=True); a = a[~a.index.duplicated()]; assert a.index.max() < C.END; c = a.close.where(a.close > 0); return c
    F = pd.DataFrame({s: rd_(s) for s in b1}); co = pd.read_parquet(f"{C.RAW}/allcoins/coins.parquet"); co = co[~co.s.str.contains("USDC|BUSD|TUSD|USDP|FDUSD|EUR|GBP|PAXG|DAI")]; Z = co.pivot_table(index="date", columns="s", values="c", aggfunc="last"); Qv = co.pivot_table(index="date", columns="s", values="qv", aggfunc="last"); assert Z.index.max() < C.END; top = Qv["2021":].median().where(Z["2021-07-01":].notna().mean() > .95).nlargest(40).index
    y = json.load; import glob; shares = {}
    for f in sorted(glob.glob(f"{C.RAW}/v2/y_*.json")):
        r = y(open(f))["chart"]["result"][0]; s = pd.Series(r["indicators"]["adjclose"][0]["adjclose"], pd.to_datetime(r["timestamp"], unit="s").normalize(), dtype=float).dropna(); s = s[~s.index.duplicated()]; assert s.index.max() < C.END; shares[os.path.basename(f)[2:-5]] = s
    Sx = pd.DataFrame(shares); O = {}
    for name, A, s0, pp in (("21 futures", F, "2005", 52), ("40 coins", Z[list(top)], "2021-07-01", 52), (f"{Sx.shape[1]} shares and funds", Sx, "2007", 52)):
        W_ = np.log(A.resample("W").last().ffill(limit=2)).diff()[s0:"2025-06-29"]; W_ = W_.loc[:, W_.notna().mean() > .9]; Wz = (W_ / W_.rolling(52, min_periods=20).std().shift(1)).clip(-6, 6).dropna(how="all"); R = Wz.values; ok = np.isfinite(R); R0 = np.where(ok, R, 0); cor = pd.DataFrame(R).corr().values; cor = np.nan_to_num(cor); np.fill_diagonal(cor, 1); ev = np.linalg.eigvalsh(cor); neff = ev.sum() ** 2 / (ev ** 2).sum(); g = np.random.default_rng(3); L_ = np.linalg.cholesky(cor + 1e-6 * np.eye(len(cor))); n, m = R.shape; yr = n / 52
        def se(like):
            q, port = [], []
            for _ in range(300):
                e = g.standard_normal((n + 60, m)); e = e @ L_.T if like else e; x = lfilter([1], [1, -.75], e, axis=0)[60:]; x = x / x.std(); q.append((x * R0).sum() / ok.sum() / R0[ok].std()); p = (x * R0).sum(1); port.append(p.mean() / p.std() * 52 ** .5)
            return float(np.std(q)), float(np.std(port))
        a, sa = se(True); b, sb = se(False); O[name] = dict(markets=m, weeks=n, average_correlation=float(cor[np.triu_indices(m, 1)].mean()), independent_markets_eigen=float(neff), independent_markets_if_clue_co_moves=float(1 / (a * a * n)), naive_error=float(ok.sum() ** -.5), link_error_co_moving_clue=a, link_error_separate_clues=b, smallest_visible_link=2.49 * a, smallest_visible_link_separate=2.49 * b, sharpe_error=sa, smallest_visible_sharpe=2.49 * yr ** -.5, years=yr)
    return O


if __name__ == "__main__":
    J = lambda n: json.load(open(f"{HERE}/out/{n}.json")); cd = J("ceil_direction"); A = World("acct"); tA = Trades(A); G = World("gold"); tG = Trades(G); which = sys.argv[1:] or ["money", "forecast", "markets"]
    if "money" in which:
        a, X = table(A, tA); g, _ = table(G, tG); m = many_tries(A, X); C.save(HERE, "power_money", dict(account=a, gold_book=g, planted_check={n: planted(A, X, n) for n in ("size at each trade, +-50%", "filter, skips 33%", "new income stream, 20% of risk")}, best_of_many=m))
        blocks = len(A.base) / C.BLOCK; pos = lambda t: float(t.money.sum() ** 2 / (t.money ** 2).sum()); ab = lambda t: float(np.abs(t.money).sum() ** 2 / (t.money ** 2).sum()); C.save(HERE, "effective_samples", dict(bitcoin=dict(days=len(A.base), trade_groups=tA.n, trades_weighted_by_money=ab(tA), blocks=blocks), gold=dict(sessions=len(G.base), trades=tG.n, trades_weighted_by_money=ab(tG), blocks=len(G.base) / C.BLOCK)))
    if "forecast" in which: tr = J("ceil_trades"); C.save(HERE, "power_forecast", dict(bitcoin=forecasts(A, tA, {"1 day": cd["acct, 1 day"]["own_position"], "5 day": cd["acct, 5 day"]["own_position"], "trade": tr["size_by_link_with_result"]}), gold=forecasts(G, tG, {"1 day": cd["gold, 1 day"]["own_position"], "5 day": cd["gold, 5 day"]["own_position"], "trade": tr["gold"]["size_by_link_with_result"]})))
    if "recent" in which or len(sys.argv) < 2:
        w = World("acct21"); t = Trades(w); a, X = table(w, t); S_ = {k: v for k, v in X.items() if "size" in k}; C.save(HERE, "power_2021_25", dict(trades=t.n, money={k: dict(error=v["error"], average_gain_of_useless=v["average_gain_of_useless"], power_1=v["power"][1]["5%"], power_3=v["power"][3]["5%"]) for k, v in a.items()}, best_of_many_size_changes=many_tries(w, S_)))
    if "markets" in which: C.save(HERE, "power_markets", markets())
