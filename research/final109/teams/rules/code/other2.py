"""Second half of other.py: books and forecasts (plan, part D)."""
from rl import *
import __main__ as M_
import income as I
qx.W = I.W = WD; I.SFX = "_f109"
def newp(): Y = yahoo_new(True); return Y
def matched():
    Y = newp(); P = dict(shares=Y["newshare"] | Y["newforeign"] | Y["miner"], index=Y["goldfund"], raw={}); I.panels = lambda which, part=None, ohlcv=False: {k: (P[k] if ohlcv else {m: F.c for m, F in P[k].items()}) for k in which}; I.matched()
def breaks():
    from micro import shapes
    from detect import detect
    rsv = "reserve" in sys.argv; SHR = "shares" in sys.argv; Z = {}; Y = newp() if SHR else None; P = (lambda A: {m: A[m] for m in sorted(A)[::2]})(Y["newshare"] | Y["newforeign"]) if SHR else coins(lambda m: reserve(m) == rsv, True); D0 = "1990" if SHR else "2018-06"
    for m, F in P.items():
        d = F.assign(date=F.index).reset_index(drop=True)
        if len(d) < 400: continue
        x = shapes(d)
        if x is not None: Z[m] = x
    avg = pd.DataFrame({m: (c.diff() / v.shift(1)).clip(-8, 8) for m, (c, v, _) in Z.items()}).mean(axis=1); H = 10; L = []; Bk = {}; Bh = {}; rets_ = pd.DataFrame({m: np.expm1(c.diff().clip(-1, 1)) for m, (c, v, _) in Z.items()}); mk = rets_.mean(axis=1)
    for m, (c, v, E) in Z.items():
        e = E[(E[:, 0] < 16) & (E[:, 4] == 1) & (E[:, 12] == 1)]; u = np.cumsum((c.diff() / v.shift(1)).clip(-8, 8).fillna(0).values); a = np.cumsum(avg.reindex(c.index).fillna(0).values); w = np.zeros(len(c))
        for t, s in zip(e[:, 3].astype(int), e[:, 1]):
            x = t + 1
            if x + H < len(c): L.append((m, c.index[t], s, s * (u[x + H] - u[x]) / H ** .5, s * (u[x + H] - u[x] - a[x + H] + a[x]) / H ** .5, 2 * .0005 / (v.values[t] * H ** .5))); w[x:x + H] += s * .01 / v.values[t]
        Bk[m] = pd.Series(w, c.index)
    T = pd.DataFrame(L, columns=["m", "t", "s", "plain", "less", "cost"]); ev = lambda x, t: I.ev_mean(x, t, "Q"); o = dict(coins=len(Z), breaks=len(T), cost=float(T.cost.mean()), less_before_cost=ev(T.less, T.t), less_after_cost=ev(T.less - T.cost, T.t), less_after_double_cost=ev(T.less - 2 * T.cost, T.t), plain_before_cost=ev(T.plain, T.t), up_breaks=ev(T.less[T.s > 0], T.t[T.s > 0]), down_breaks=ev(T.less[T.s < 0], T.t[T.s < 0]), by_year={int(y): float(q.less.mean()) for y, q in T.groupby(T.t.dt.year)})
    W_ = pd.DataFrame(Bk); R = rets_.reindex(W_.index); n = W_.notna().sum(axis=1).clip(lower=20); X = W_.fillna(0).div(n, axis=0); net = X.sum(axis=1)
    def f(cm): g_ = (X.shift(1) * R.fillna(0)).sum(axis=1) - net.shift(1) * mk.reindex(X.index).fillna(0); return (g_ - .0005 * cm * (X.diff().abs().sum(axis=1) + net.diff().abs()).shift(1).fillna(0))[D0:]
    sx = "_reserve" if rsv else "_shares" if SHR else ""; o["book"] = M_.money("TECH-ACCOUNT" + sx, f); M_.put("breaks" + sx, o)
def dips():
    E_, btc, _ = early(); L = []; X, Tw = {}, {}
    for m, c in E_.items():
        g, _ = I.sig(c); w = I.hold(g); r = c.pct_change().fillna(0); a = np.flatnonzero(np.diff(np.r_[0, w]) > 0); a = a[(a >= 200) & (a + 6 < len(c))]; x = c.values; q = pd.Series(x).shift(-6) / pd.Series(x).shift(-1) - 1; up = (c > c.rolling(200).mean()).values & (np.arange(len(c)) >= 200)
        if len(a) and up.sum() > 20: L.append(pd.DataFrame(dict(t=c.index[a], x=100 * (np.clip(x[a + 6] / x[a + 1] - 1, -.8, 1.5) - q[up].clip(-.8, 1.5).mean()), m=m)))
        H = pd.Series(w, c.index).where(np.arange(len(c)) >= 200, 0.).shift(2).fillna(0); X[m] = (H, r)
    T = pd.concat(L); f = lambda cm: pd.DataFrame({m: h * r - h.diff().abs().fillna(0) * .002 * cm for m, (h, r) in X.items()}).clip(-.9, 3).sum(axis=1)["2014-06":] / pd.DataFrame({m: r for m, (h, r) in X.items()}).notna().sum(axis=1).clip(lower=15).rolling(30, min_periods=1).max()["2014-06":]
    M_.put("dips", dict(excess=I.ev_mean(T.x, T.t, "M"), trades=len(T), coins=T.m.nunique(), book=M_.money("COIN-DIPS", f)))
def hedge():
    E_, btc, _ = early(); E_["btc0"] = btc; E_ = E_ | coins(lambda m: True, True); A, B_ = {}, {}
    for m, c in E_.items():
        c = c.c if isinstance(c, pd.DataFrame) else c; r = c.pct_change().fillna(0).clip(-.9, 3); v = r.ewm(halflife=20, min_periods=40).std(); s = (.01 / v).clip(upper=1); g, _ = I.sig(c, ma=0); h = (pd.Series(I.hold(g), c.index) * s).shift(2).fillna(0); A[m] = (h * r - h.diff().abs().fillna(0) * .0015)[60:]; h = ((c > c.shift(30)) * s).shift(2).fillna(0); B_[m] = (h * r - h.diff().abs().fillna(0) * .0015)[60:]
    a, t = (pd.DataFrame(x).mean(axis=1)["2013-09":] for x in (A, B_)); per = lambda s: s.groupby(s.index.to_period("M")).sum(); k = .1 / (a.std() * 365 ** .5); a, t = per(a) * k * 100, per(t); lo = t < 0; q = lambda z: dict(value=float(z.mean()), se=float(z.std() / len(z) ** .5), months=len(z)); u = q(a[lo]); M_.put("hedge", dict(in_months_trend_loses=u, other_months=q(a[~lo]), link=float(a.corr(t)), equivalence=res.equivalence(u["value"], u["se"], .20), markets=len(E_)))
def value():
    d = pd.read_csv(f"{WD}/whl/linearmodels/datasets/french/french.csv.bz2"); d["dates"] = pd.to_datetime(d.dates); d = d.set_index("dates"); H, S = d.HML, d.Mom
    if S.abs().max() > 1: H, S = H / 100, S / 100
    def one(a, z, cv=.015, cs=.03):
        v = lambda x, c: (lambda y: y / x.expanding(36).std().shift(1) * .1 / 12 ** .5)(x - c / 12); q = pd.DataFrame(dict(v=v(H, cv), s=v(S, cs))).dropna()[a:z]; x = q.values; n = len(x)
        def g(x): sr = lambda y: y.mean(-2) / y.std(-2) * 12 ** .5; s1 = sr(x); r = ((x[..., 0] - x[..., 0].mean(-1, keepdims=True)) * (x[..., 1] - x[..., 1].mean(-1, keepdims=True))).mean(-1) / x[..., 0].std(-1) / x[..., 1].std(-1); K = 14 * ((1.88 + .2 * s1[..., 0] + .2 * s1[..., 1]) / np.sqrt(1.08 + .08 * r) - (1.88 + .2 * s1[..., 1]) / np.sqrt(1.04)); c = sr(x.mean(-1, keepdims=True))[..., 0]; return np.stack([s1[..., 0], s1[..., 1], r, K, 2.75 * (c - s1[..., 1])], -1)
        rng = np.random.default_rng(5); i = (rng.integers(0, n - 12, (3000, n // 12 + 1))[..., None] + np.arange(12)).reshape(3000, -1)[:, :n]; e = g(x[i]).std(0); m = g(x); return dict(months=n) | {k: (round(float(p), 3), round(float(w), 3)) for k, p, w in zip(("value_sr", "strength_sr", "link", "value_added_as_extra_20pct_book_points", "half_half_instead_of_strength_points"), m, e)}
    P = (("1949", "2017"), ("1992", "2017"), ("2007", "2017")); M_.put("value", {f"{a}-{z}": one(a, z) for a, z in P} | {f"doubled {a}-{z}": one(a, z, .03, .06) for a, z in P})
def frog():
    Y = yahoo_new(); f = lambda X: I.bd(pd.DataFrame(X)); A = f(Y["newshare"] | Y["newforeign"]); O_ = f(panels(("shares",), "all")["shares"]); O = dict(new=M_.money("Q5-FROG", lambda cm: I.frogbook(A, 252, 21, .0005, cm=cm))); J = pd.concat([A, O_], axis=1); O["new_and_old_foreign"] = res.sr(calm_(I.frogbook(J, 252, 21, .0005))); O["shares"] = (A.shape[1], O_.shape[1]); g = np.random.default_rng(10900500); R = []
    for w in range(24):                                       # made-up share markets: slow news continues for a year, sudden news does not; shares that lost 90% from their start die
        n, T_ = 500, 2520; ix = pd.bdate_range("2000-01-03", periods=T_); per = np.repeat(np.arange(T_ // 126 + 1), 126)[:T_]; slow = (g.random((per.max() + 1, n)) < .5); z = g.normal(size=(per.max() + 1, n)); dr = np.zeros((T_, n)); eff = .0004 if w % 2 else 0.
        r = .011 * 1.6 * g.standard_t(5, size=(T_, 1)) * .4 + .02 * g.standard_t(5, size=(T_, n)) * .77 + .0003; r += slow[per] * z[per] * .0010; jd = g.integers(0, 126, (per.max() + 1, n)); 
        for p in range(per.max() + 1): t = p * 126 + jd[p]; k = t < T_; r[t[k], np.flatnonzero(k)] += (~slow[p] * z[p] * .126)[k]
        lag = np.vstack([np.zeros((1, n)), (slow * z)[:-1]]) + np.vstack([np.zeros((2, n)), (slow * z)[:-2]]); r += eff * lag[per]; c = np.exp(np.cumsum(np.clip(r, -.6, .6) - .5 * .0005, 0)); dead = np.maximum.accumulate(c < .1, 0); full = pd.DataFrame(np.where(np.vstack([np.zeros((1, n), bool), dead[:-1]]), np.nan, c), ix); surv = full.loc[:, ~dead[-1]]; k = lambda X: res.sr(I.frogbook(X, 252, 21, 0.), 252, B=50)["sr"]; R.append((eff > 0, k(full), k(surv), float(dead[-1].mean())))
    R = np.array(R, float); O["made_up"] = {q: dict(all_shares=float(R[R[:, 0] == e, 1].mean()), survivors_only=float(R[R[:, 0] == e, 2].mean()), se=float((R[R[:, 0] == e, 2] - R[R[:, 0] == e, 1]).std() / (R[:, 0] == e).sum() ** .5), died=float(R[:, 3].mean())) for q, e in (("no effect", 0), ("true effect", 1))}; M_.put("frog", O)
calm_ = lambda x: x.dropna().pipe(lambda x: x.reindex(pd.date_range(x.index[0], min(x.index[-1], END - D))).fillna(0))
def funds():
    Y = {m: c for m, c in yahoo_new()["cta"].items() if m not in ("CCRSX", "FUTS")}; R = pd.DataFrame({m: c.pct_change().clip(-.15, .15) - rf(c.index) for m, c in Y.items()}); n = R.notna().sum(axis=1); x = R.mean(axis=1)[n >= 3]; ann = {m: (round(float(R[m].mean() / R[m].std() * 252 ** .5), 2), str(R[m].dropna().index[0])[:7]) for m in R}; O = M_.money("MI1-D5", lambda cm: x - .01 / 252 * cm / 2); O["each"] = ann; O["funds"] = len(Y); M_.put("funds", O)
