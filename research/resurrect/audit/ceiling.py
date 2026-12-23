"""RESURRECT-1 audit: ceilings. How many points a year each kind of skill could add at equal risk, by level of skill. All 'truth' arrays hold the future: diagnostics only."""
from aud import *
RHO = [0, .02, .05, .1, .2, .3, 1.]; AUC = [.5, .52, .55, .6, .7, 1.]; REP = 100; CL = lambda x: np.clip(x, -2, 2) / 2
def best_of(f, ks, reps):
    """f(k, rep) -> gain. Best average over the choices ks (0 = do nothing is always allowed). Returns gain, spread, choice, gain if forced to act (best acting choice)."""
    A = {k: np.array([f(k, i) for i in range(reps)]) for k in ks}; k = max(A, key=lambda q: A[q].mean()); m = A[k].mean(); return dict(gain=max(0., float(m)), spread=float(A[k].std()), choice=k if m > 0 else 0, acting=float(m))
def mix(z, rho, noise): return rho * z + (1 - rho * rho) ** .5 * noise
def ladder(levels, make, use, ks, reps=REP):
    O = {}
    for lv in levels:
        n = 1 if lv == 1 else reps; X = [make(lv, np.random.default_rng([77, i])) for i in range(n)]; O[lv] = best_of(lambda k, i: use(k, X[i]), ks, n)
    return O
def two(flag, auc, g, w=None):
    """Score that says 'yes' with a given AUC and nothing else about size."""
    e = g.standard_normal(len(flag)) if w is None else sticky(g, len(flag), w); return flag * 1e6 + e if auc == 1 else dprime(auc) * flag + e


def direction(w, days):
    y = w.ahead(days); z = nrank(np.where(w.in_window(), y, np.nan)); mk = lambda r, g: mix(z, r, sticky(g, len(z), days))
    return dict(own_position=ladder(RHO, mk, lambda k, x: w.gain(w.own(k * CL(x))), (.1, .25, .5, 1, 2, 4)), size_within_trend=ladder(RHO, mk, lambda k, x: w.gain(w.mult(np.clip(1 + k * x, 0, 2))), (.1, .25, .5, 1, 2)))
def direction_missing(w, t, n_miss, rho, days=5):
    """Same skill, but the sign is wrong while the n biggest winning trades run."""
    y = w.ahead(days); z = nrank(np.where(w.in_window(), y, np.nan)); top = np.argsort(t.money)[::-1][:n_miss]; bad = np.isin(t.idx[MID, 0] if w.scope != "gold" else t.idx[:, 0], top)
    return ladder([rho], lambda r, g: (lambda x: np.where(bad, -np.abs(x), x))(mix(z, r, sticky(g, len(z), days))), lambda k, x: w.gain(w.own(k * CL(x))), (.1, .25, .5, 1, 2, 4))[rho]
def winners(w, t, miss=0):
    y = np.where(t.use, t.y, np.nan); big = (y > np.nanquantile(y, .9)).astype(float); top = np.argsort(np.where(t.use, t.money, -9))[::-1][:miss]
    def mk(a, g): x = two(big, a, g); x = np.clip(x, -5, 5) if a < 1 else np.where(big > 0, 1., -1.); x = x - x[t.use].mean(); x[top] = -np.abs(x[top]) if miss else x[top]; return x
    return ladder(AUC, mk, lambda k, x: w.gain(t.run(np.clip(1 + k * x, 0, 2))), (.1, .25, .5, 1, 2, 5))
def losers(w, t, miss=0, levels=AUC):
    lose = (t.res < 0).astype(float); top = np.argsort(np.where(t.use, t.money, -9))[::-1][:miss]; share = lose[t.use].mean()
    def mk(a, g): x = two(lose, a, g); x[top] = 1e9 if miss else x[top]; return x
    def use(k, x):
        """k below 1: skip that share of trades. k from 10: shade the size by the score instead, strength k - 10."""
        if k >= 10: q = np.clip(x, -6, 6); return w.gain(t.run(np.clip(1 - (k - 10) * (q - q[t.use].mean()), 0, 2)))
        m = np.ones(len(x)); c = np.quantile(x[t.use], 1 - k); m[x >= c] = 0; return w.gain(t.run(m))
    return ladder(levels, mk, lambda k, x: use(k, x), (.1, .2, .3, .5, float(share), 10.1, 10.25, 10.5))
def trade_link(w, t):
    """Trade size by a score linked with the trade's whole result (rank link), not only with a class."""
    z = nrank(np.where(t.use, t.y, np.nan)); return ladder(RHO, lambda r, g: mix(z, r, g.standard_normal(len(z))), lambda k, x: w.gain(t.run(np.clip(1 + k * x, 0, 2))), (.1, .25, .5, 1, 2, 5))
def volatility(w, n=5):
    r = np.r_[0, w.px[1:] / w.px[:-1] - 1]; a = w.lag - 1; f = np.sqrt(pd.Series(r ** 2).rolling(n).mean().shift(-n - a)).ffill().values + 1e-9; k = w.in_window(); lf, lv = np.log(f), np.log(w.v); b = np.polyfit(lv[k], lf[k], 1); e = lf - np.polyval(b, lv); sd = e[k].std(); z = e / sd
    use = lambda s, x: w.gain(w.mult(np.clip(np.exp(-s * x), .25, 4)))
    # shrunk forecast of the missing part: link x its size
    O = ladder(RHO, lambda r_, g: r_ * sd * mix(z, r_, sticky(g, len(z), n)), use, (.25, .5, 1)); O["link of today's estimate with the next days' volatility"] = float(st.spearmanr(w.v[k], f[k])[0]); return O
def crash(w, n=5):
    y = w.ahead(n) * w.v * n ** .5; hold = np.zeros(len(y), bool); s = MID if w.scope != "gold" else np.arange(w.n); hold[:] = w.h[s].mean(1) > 0; k = w.in_window() & hold & np.isfinite(y); bad = (k & (y < np.quantile(y[k], .05))).astype(float)
    def use(c, x): m = np.ones(len(x)); m[k & (x >= np.quantile(x[k], 1 - c % 1))] = .5 if c > 1 else 0; return w.gain(w.mult(m))
    O = ladder(AUC, lambda a, g: two(bad, a, g, n), use, (.05, .1, .2, .3, 1.05, 1.1, 1.2, 1.3)); O["days"] = int(bad.sum()); return O
def exits(w, t):
    """Leave a trade for good when the score says little is left."""
    ix = t.idx[MID, 0] if w.scope != "gold" else t.idx[:, 0]; e = np.array(t.end); last = (e[np.maximum(ix, 0)] + 1); px = P if w.scope != "gold" else w.px; last = np.minimum(last, len(px) - 1); rem = np.where(ix >= 0, np.log(px[last] / w.px), np.nan); left = np.maximum((last - (MID if w.scope != "gold" else np.arange(w.n))) / (4 if w.scope != "gold" else 1), 1); k = w.in_window() & (ix >= 0); z = nrank(np.where(k, rem / w.v / left ** .5, np.nan)); grp = pd.Series(ix)
    def use(c, x): out = pd.Series(np.where(k & (x <= np.quantile(x[k], c)), 1., 0.)); m = 1 - out.groupby(grp).cummax().values; m[ix < 0] = 1; return w.gain(w.mult(m))
    O = ladder(RHO, lambda r, g: mix(z, r, sticky(g, len(z), 10)), use, (.02, .05, .1, .2, .3)); m = np.ones(len(ix))
    for j in np.unique(ix[k]): q = np.flatnonzero(ix == j); m[q[np.argmax(w.px[q]):]] = 0
    O["impossible: every trade sold at its top"] = w.gain(w.mult(m)); return O
def news(w):
    y = w.ahead(1); k = w.in_window() & np.isfinite(y); z = nrank(np.where(k, y, np.nan)); O = {}
    for f in (.05, .1, .25):
        def mk(r, g): return np.where(k & (g.random(len(z)) < f), mix(z, r, g.standard_normal(len(z))), 0.)
        O[f] = ladder(RHO, mk, lambda c, x: w.gain(w.own(c * CL(x), 0.)), (.25, .5, 1, 2, 4))
    return O
def execution(w):
    """Every order of the four books may wait six hours if the score says the price will move our way."""
    dH = np.diff(np.r_[np.zeros((1, 4)), H], axis=0) / 4; nx = np.r_[R6[1:], 0]; z = nrank(np.where(DI >= 0, nx, np.nan)); turn = np.abs(dH[DI >= 0]).sum() / (T / 365)
    def run(p): o = np.bincount(np.maximum(DI, 0), np.where(DI >= 0, p, 0), T)[:T]; return w.gain(w.b0 + w.wt * o)
    O = ladder(RHO, lambda r, g: mix(z, r, g.standard_normal(len(z))), lambda k, x: run(-(np.maximum(dH, 0) * (x < 0)[:, None] + np.minimum(dH, 0) * (x > 0)[:, None]).sum(1) * nx), (1,)); O["orders, times the book a year"] = float(turn); lo = np.min([np.r_[P[j:], np.full(j, np.inf)] for j in range(5)], 0) / P - 1; hi = np.max([np.r_[P[j:], np.zeros(j)] for j in range(5)], 0) / P - 1
    O["impossible: best price of the next 24 h"] = run(-(np.maximum(dH, 0) * lo[:, None] + np.minimum(dH, 0) * hi[:, None]).sum(1)); O.update({f"each order {c:.2%} cheaper": run(np.abs(dH).sum(1) * c) for c in (.0005, .001)}); return O
def streams(w):
    S = w.base.mean() / w.sd * w.ppy ** .5; vol = 100 * w.sd * w.ppy ** .5; O = {}
    for s in (0, .2, .4, .7, 1.):
        for c in (-.2, 0., .2, .4):
            f = lambda q: (((1 - q) * S + q * s) / ((1 - q) ** 2 + q * q + 2 * q * (1 - q) * c) ** .5 - S) * vol; b = max(0., ((S * S + s * s - 2 * c * S * s) / (1 - c * c)) ** .5 - S) * vol if s > c * S else 0.; O[f"Sharpe {s}, link {c}"] = dict(at_10=f(.1), at_20=f(.2), at_25=f(.25), best_share=b)
    return dict(sharpe_of_best=S, volatility=vol, table=O)
def dips(w):
    def yj(s_): r = json.load(open(f"{C.RAW}/c1/y_{s_}.json"))["chart"]["result"][0]; a = pd.Series(r["indicators"]["adjclose"][0]["adjclose"], pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(r["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize(), dtype=float).dropna(); a = a[~a.index.duplicated()]; assert a.index.max() < C.END; return a
    FUNDS = ["IWM", "EFA", "EEM", "QQQ", "EWG", "EWU", "EWJ", "EWH", "EWA", "XLF", "XLK"]
    ix = pd.date_range(S0 - pd.Timedelta(days=60), "2025-06-30"); E = []
    for n, s in enumerate(FUNDS):
        c = yj(s)["2001-01-01":]; l = np.log(c); r = l.diff(); v = r.rolling(60, min_periods=40).std(); sg = ((c > c.rolling(200).mean()) & (l - l.shift(5) < -v * 5 ** .5)).values; i = 0; x = c.values; q = c.index
        while i < len(c) - 7:
            if sg[i]: E.append((q[i], [(q[j], x[j] / x[j - 1] - 1) for j in range(i + 2, i + 7)], x[i + 6] / x[i + 1] - 1)); i += 6
            else: i += 1
    E = [e for e in E if e[1][0][0] >= S0]; y = np.array([e[2] for e in E]) - .001; day = np.array([[(d - S0).days for d, _ in e[1]] for e in E]); val = np.array([[b for _, b in e[1]] for e in E]) / 11; val[:, 0] -= .0005 / 11; val[:, 4] -= .0005 / 11; good = (y > 0).astype(float); week = pd.factorize(pd.DatetimeIndex([e[0] for e in E]).to_period("W"))[0]
    def stream(m): return np.bincount(day.ravel(), (val * m[:, None]).ravel(), T)[:T]
    full = stream(np.ones(len(y))); add = lambda s: w.gain((lambda b: .8 * b + .2 * s * b.std() / s.std())(w.b0)); plain = add(full)
    def mk(a, g): return -good * 1e6 if a == 1 else -dprime(a) * good + .7 ** .5 * g.standard_normal(week.max() + 1)[week] + .3 ** .5 * g.standard_normal(len(y))
    def use(c, x): m = np.ones(len(x)); m[x >= np.quantile(x, 1 - c)] = 0; return add(stream(m)) - plain
    O = ladder(AUC, mk, use, (.1, .2, .35, .5, float(1 - good.mean()))); return dict(dips=len(y), good=float(good.mean()), sharpe_plain=C.sharpe(full), plain_dips_at_20pct_of_risk=plain, extra_from_choosing=O)
def example(w, t):
    """Real payoffs. Call = keep or skip each trade. A: right on 55% of trades, but its misses fall on the biggest winners. B: right on 45%, and never skips a big winner."""
    u = np.flatnonzero(t.use); win = t.res[u] > 0; o = u[np.argsort(-t.money[u])]; n = len(u); big = o[:int(round(.1 * n))]; g = np.random.default_rng(5); O = dict(trades=n, winners=float(win.mean()), average_win_pct=100 * float(t.res[u][win].mean()), average_loss_pct=100 * float(t.res[u][~win].mean()), top10pct_share_of_profit=float(t.money[big].sum() / t.money[u].sum()))
    def acc(m): return float(np.mean((m[u] > 0) == (t.res[u] > 0)))
    G = {"A": [], "B": []}; R_ = {"A": [], "B": []}; right = dict(A=int(round(.55 * n)), B=int(round(.45 * n)))
    for name in G:
        for _ in range(300):
            wrong = n - right[name]
            if name == "A": must = big; rest = np.setdiff1d(u, big); w_ = np.r_[must, g.choice(rest, wrong - len(must), False)]
            else: rest = np.setdiff1d(u, big); w_ = g.choice(rest, wrong, False)
            m = np.ones(len(t.res)); keep = t.res > 0; keep[w_] = ~keep[w_]; m[u] = keep[u]; G[name].append(w.gain(t.run(m))); R_[name].append(acc(m))
    for name in G: O[name] = dict(right=float(np.mean(R_[name])), gain=float(np.mean(G[name])), low=float(np.quantile(G[name], .05)), high=float(np.quantile(G[name], .95)))
    # same accuracy, misses anywhere
    for q in (.45, .5, .55, .6): X = []; [X.append(w.gain(t.run((lambda m, k: (m.__setitem__(u, k[u]), m)[1])(np.ones(len(t.res)), (lambda k, z: (k.__setitem__(z, ~k[z]), k)[1])(t.res > 0, g.choice(u, int(round((1 - q) * n)), False)))))) for _ in range(300)]; O[f"right {q:.0%}, misses anywhere"] = [float(np.mean(X)), float(np.std(X))]
    return O


if __name__ == "__main__":
    A = {s: World(s) for s in ("acct", "btc18", "gold")}; Tr = {s: Trades(A[s]) for s in A}; which = sys.argv[1:] or ["direction", "trades", "other", "compare"]
    if "direction" in which: C.save(HERE, "ceil_direction", {f"{s}, {d} day": direction(A[s], d) for s, d in (("acct", 1), ("acct", 5), ("gold", 1), ("gold", 5))} | {f"acct, 5 day, wrong during the {n} biggest winners, link {r}": direction_missing(A["acct"], Tr["acct"], n, r) for n in (3, 5) for r in (.1, .2, .3)})
    if "trades" in which: w, t = A["acct"], Tr["acct"]; C.save(HERE, "ceil_trades", dict(winners=winners(w, t), winners_wrong_on_top3=winners(w, t, 3), winners_wrong_on_top5=winners(w, t, 5), losers=losers(w, t), losers_wrong_on_top3=losers(w, t, 3), losers_wrong_on_top5=losers(w, t, 5), size_by_link_with_result=trade_link(w, t), gold=dict(winners=winners(A["gold"], Tr["gold"]), losers=losers(A["gold"], Tr["gold"]), size_by_link_with_result=trade_link(A["gold"], Tr["gold"])), example=example(w, t)))
    if "other" in which: w, t = A["acct"], Tr["acct"]; C.save(HERE, "ceil_other", dict(volatility=volatility(w), volatility_gold=volatility(A["gold"]), crash=crash(w), exits=exits(w, t), news=news(w), execution=execution(w), streams=streams(w), dips=dips(w)))
    if "recent" in which or len(sys.argv) < 2: w = World("acct21"); t = Trades(w); C.save(HERE, "ceil_2021_25", dict(trades=t.n, winners=winners(w, t), size_by_link_with_result=trade_link(w, t), losers=losers(w, t)))
    if "compare" in which: w, t = A["btc18"], Tr["btc18"]; C.save(HERE, "ceil_btc18", dict(direction5=direction(w, 5), winners=winners(w, t), losers=losers(w, t), size_by_link_with_result=trade_link(w, t), volatility=volatility(w), exits=exits(w, t)))
