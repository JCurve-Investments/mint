"""BOTTLENECK-1 registered tests (PREREG_BOTTLENECK1.md). usage: tests.py n1|...|n10|holm"""
from base import *
import step1 as G
NY = lambda ix, h: (pd.DatetimeIndex(ix) + pd.Timedelta(hours=h)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)


def block_rho(x, y, t, L=60, B=5000, groups=None):
    """Rank correlation; whole blocks of L rows (or whole groups) resampled."""
    x, y = np.asarray(x, float), np.asarray(y, float); k = np.isfinite(x) & np.isfinite(y); x, y, t = x[k], y[k], pd.DatetimeIndex(np.asarray(t)[k]); a, b = st.rankdata(x), st.rankdata(y); a, b = (a - a.mean()) / a.std(), (b - b.mean()) / b.std(); g = np.random.default_rng(96); M = np.c_[a, b, a * a, b * b, a * b, np.ones(len(a))]
    if groups is None: C = np.r_[np.zeros((1, 6)), np.cumsum(M, 0)]; i = g.integers(0, len(a) - L + 1, (B, len(a) // L)); S = (C[i + L] - C[i]).sum(1)
    else: _, q = np.unique(np.asarray(groups)[k], return_inverse=True); W = np.zeros((q.max() + 1, 6)); np.add.at(W, q, M); S = np.array([W[g.integers(0, len(W), len(W))].sum(0) for _ in range(B)])
    m = S / S[:, 5:]; r = (m[:, 4] - m[:, 0] * m[:, 1]) / np.sqrt((m[:, 2] - m[:, 0] ** 2) * (m[:, 3] - m[:, 1] ** 2)); rho0 = float((a * b).mean()); h = len(x) // 2; c = lambda s: float(st.spearmanr(x[s], y[s])[0]); hi = x > np.median(x)
    return dict(n=len(x), first=str(t[0])[:10], last=str(t[-1])[:10], rho=rho0, se=r.std(), p=float((r - r.mean() >= rho0).mean()), smallest_visible=2.49 * r.std(), halves=[c(slice(0, h)), c(slice(h, None))], average_outcome_pct_low_high=[100 * y[~hi].mean(), 100 * y[hi].mean()])
def gld_next(ix):
    """GLD from the next open to the open 5 sessions later, dividends none."""
    o = np.log(yh("GLD").open); return (o.shift(-6) - o.shift(-1)).reindex(ix)
def btc_from(u, h=120):
    l = np.log(kl("spot").c); u = pd.DatetimeIndex(u); return l.reindex(u + pd.Timedelta(hours=h)).values - l.reindex(u).values
def x1():
    q = np.log(yh("GLD").adj).diff(); e = beta_resid(np.log(yh("GDX").adj).diff().reindex(q.index), q); return (e / e.rolling(250, min_periods=60).std().shift(1)).clip(-4, 4).rolling(5).mean()
def x2(): return miners().mean(axis=1).rolling(5, min_periods=4).mean()["2018-06-01":]
def x3(): a, z = trend_book(yh("GLD").adj); return (z - a).dropna()
def x4():
    s = store("y_btc", "close"); s.index = s.index.normalize(); b = btc_day(); s = pd.concat([s[s.index < b.index[0]], b]); a, z = trend_book(s); return (z - a)["2017-09-01":].dropna()
def x9():
    f = yh("BTCF").close; s = pd.Series(kl("spot").c.reindex(NY(f.index, 16)).values, f.index); b = np.log(f / s).clip(-.1, .1); return (b.rolling(5).mean() - b.shift(5).rolling(20).mean()).dropna()


def n1(): x = x1(); save("N1", block_rho(x, gld_next(x.index), x.index))
def n2(): x = x2(); save("N2", block_rho(x, btc_from(NY(x.index, 17)), x.index))
def n3(): x = x3(); save("N3", block_rho(x, gld_next(x.index), x.index))
def n4(): x = x4(); save("N4", block_rho(x, btc_from(x.index), x.index))
def n9(): x = x9(); save("N9", block_rho(x, btc_from(NY(x.index, 17)), x.index))
def n5():
    f = store("b_btc_funding_8h_v", "funding_rate_8h"); f.index = f.index.round("h"); l = np.log(kl("um").c); t = f.index[8 // 8:]; H = pd.Timedelta(hours=1); x = f.shift(1).reindex(t); pre, post = l.reindex(t).values - l.reindex(t - H).values, l.reindex(t + H).values - l.reindex(t).values; w = t.to_period("W").astype(str); r = block_rho(x, post - pre, t, groups=w); hi = (x > x.quantile(.8)).values
    r["before_bp_high_funding_vs_rest"] = [1e4 * np.nanmean(pre[hi]), 1e4 * np.nanmean(pre[~hi])]; r["after_bp_high_funding_vs_rest"] = [1e4 * np.nanmean(post[hi]), 1e4 * np.nanmean(post[~hi])]; r["by_hour"] = {int(h): rho(x[t.hour == h].values, (post - pre)[t.hour == h])[0] for h in (0, 8, 16)}; save("N5", r)
def n6():
    l = np.log(kl("spot").c); d = pd.date_range("2019-07-01", "2025-06-30"); a, b, c = (l.reindex(NY(d - (D if h == 0 else 0 * D), 16 if h == 0 else h)).values for h in (0, 15, 16)); x, y = b - a, c - b; wk = d.weekday < 5; late = d >= "2023-07-01"; w = d.to_period("W").astype(str); r = block_rho(x[wk & late], y[wk & late], d[wk & late], groups=w[wk & late])
    q = lambda m: block_rho(x[m], y[m], d[m], groups=w[m]); f = lambda m: {k: q(m)[k] for k in ("n", "rho", "p")}; r["weekends"] = f(~wk & late); r["before_the_funds"] = f(wk & ~late); m = wk & late; r["follow_the_day_bp_per_trade_before_costs"] = 1e4 * np.nanmean(np.sign(x[m]) * y[m]); big = m & (np.abs(x) > .03); r["same_on_days_over_3pct"] = [1e4 * np.nanmean(np.sign(x[big]) * y[big]), int(big.sum())]; save("N6", r)


def warn(name, px, on, X, start):
    from sklearn.linear_model import LogisticRegression
    l = np.log(px); r = l.diff(); v = np.sqrt((r ** 2).ewm(halflife=20, min_periods=40).mean()); y = ((l.shift(-10) - l) < -v * 10 ** .5).astype(float).where(l.shift(-10).notna()); base = pd.DataFrame(dict(v=np.log(v), m=(l - l.shift(5)) / (v * 5 ** .5), d=(l - l.rolling(60).max()) / (v * 60 ** .5)))
    x = X.ffill(limit=4).reindex(px.index, method="ffill", limit=4); c = x.rolling(5).sum(); z = ((c - c.shift(5).rolling(250, min_periods=60).mean()) / c.shift(5).rolling(250, min_periods=60).std()).clip(-4, 4); ok = on.reindex(px.index).fillna(False) & y.notna() & base.notna().all(axis=1); full = pd.concat([base, z.fillna(0)], axis=1); P = {}
    for n, F_ in (("base", base), ("full", full)):
        p = pd.Series(np.nan, px.index); A, Y, ix = F_.values, y.values, px.index
        for a in pd.date_range(start, END, freq="365D"):
            tr = (ok & (ix < a - 20 * D)).values; te = (ok & (ix >= a) & (ix < a + 365 * D)).values
            if te.any(): mu, sg = A[tr].mean(0), A[tr].std(0) + 1e-9; m = LogisticRegression(C=.05, max_iter=2000).fit((A[tr] - mu) / sg, Y[tr]); p[te] = m.predict_proba((A[te] - mu) / sg)[:, 1]
        P[n] = p
    k = P["full"].notna(); yy = y[k]; ll = lambda p: -(yy * np.log(p) + (1 - yy) * np.log(1 - p)).values; auc = lambda p: float(st.mannwhitneyu(p[yy == 1], p[yy == 0]).statistic / ((yy == 1).sum() * (yy == 0).sum())); s = loss_stats(ll(P["base"][k]), ll(P["full"][k])); s.update(events_pct=100 * yy.mean(), auc=[auc(P["base"][k]), auc(P["full"][k])], first=str(yy.index[0])[:10]); a = z[k].abs() > 2; s["count_of_alarms_auc"] = auc(a.sum(axis=1)); save(name, s)
def clues(asset): return pd.DataFrame({k: v[~v.index.duplicated(keep="last")] for k, v in G.clue_series()[asset == "gold"].items()})
def n7():      # N7 and N8 were first run with a fault (clues with weekend gaps were left blank); out/N7_first.json, N8_first.json
    p = yh("GLD").adj; warn("N7", p, p.rolling(35).mean() > p.rolling(138).mean(), clues("gold"), "2010-01-01")
def n8(): p = btc_day(); warn("N8", p, p > p.shift(30), clues("btc"), "2021-07-01")


def n10(name="N10", lim=5., stay=0.):
    s = store("y_btc", "close"); s.index = s.index.normalize(); p = px6(); g = np.random.default_rng(8); fits = {}
    for y in range(2018, 2026):
        q = s[s.index < f"{y}-01-01"]; r = np.log(q).diff().dropna(); v = np.sqrt((r ** 2).ewm(halflife=20).mean()).shift(1); z = (r / v).iloc[60:].clip(-lim, lim).values; sd = z.std(); m, P = G.hmm(z / sd, 100, stay)
        if m[0] < m[1]: m, P = m[::-1], P[::-1, ::-1]
        T, N = 1500, 400; x = np.zeros((T, N)); w = np.zeros((T, N)); c = g.random(N) < .5; pr = np.full(N, .5)
        for t in range(T): c = np.where(g.random(N) < np.where(c, P[0, 0], P[1, 1]), c, ~c); x[t] = np.where(c, m[0], m[1]) + g.normal(size=N); k = pr * P[0, 0] + (1 - pr) * P[1, 0]; lr = np.exp((m[0] - m[1]) * x[t] - (m[0] ** 2 - m[1] ** 2) / 2); pr = k * lr / (k * lr + 1 - k); w[t] = pr
        f = lambda c0: ((w[:-1] > c0) * x[1:]).mean() / (((w[:-1] > c0) * x[1:]).std() + 1e-9); cut = max(np.arange(.05, .95, .05), key=f); fits[y] = (m, P, sd, float(cut))
    held = []
    def sig(h, q):
        l = np.log(q); r = l.diff(); v = np.sqrt((r ** 2).ewm(halflife=20).mean()).shift(1); z = (r / v).clip(-lim, lim).values; pr, o = .5, np.zeros(len(q))
        for i, t in enumerate(q.index):
            if t.year < 2018: continue
            m, P, sd, cut = fits[t.year]; k = pr * P[0, 0] + (1 - pr) * P[1, 0]; e = z[i] / sd if np.isfinite(z[i]) else 0.; lr = np.exp((m[0] - m[1]) * e - (m[0] ** 2 - m[1] ** 2) / 2); pr = k * lr / (k * lr + 1 - k); o[i] = pr > cut
        held.append((o[q.index.year >= 2018].mean(), on_signal(q)[q.index.year >= 2018].mean(), np.abs(np.diff(o)).sum())); return o
    r, _, _ = money(p, sig, "2018-01-01"); r["fits"] = {y: [*map(float, m), P[0, 0], P[1, 1], c] for y, (m, P, _, c) in fits.items()}; r["share_in_market_new_old_and_changes"] = np.mean(held, 0).tolist(); save(name, r)
def n10b(): n10("N10b", 2.5, .95)


# ------------------------------------------------------------ amendment 1: the leads on markets not used before
def pooled(name, parts):
    """parts: {market: (x, y, dates)}; ranks inside each market, whole months resampled over all markets together."""
    X, Y, T, E = [], [], [], {}
    for m, (x, y, t) in parts.items():
        x, y = np.asarray(x, float), np.asarray(y, float); k = np.isfinite(x) & np.isfinite(y)
        if k.sum() < 60: continue
        a, b = st.rankdata(x[k]) / k.sum() - .5, st.rankdata(y[k]) / k.sum() - .5; X.append(a); Y.append(b); T.append(np.asarray(t)[k]); E[m] = float(st.spearmanr(x[k], y[k])[0])
    x, y, t = np.concatenate(X), np.concatenate(Y), pd.DatetimeIndex(np.concatenate(T)); o = np.argsort(t.values, kind="stable"); x, y, t = x[o], y[o], t[o]; r = block_rho(x, y, t, groups=t.strftime("%Y%m").values); r.pop("average_outcome_pct_low_high"); r["markets"] = len(E); r["markets_right_sign"] = sum(v > 0 for v in E.values())
    if len(E) < 30: r["by_market"] = E
    save(name, r)
def n1r():
    P = {}
    for f, m in (("SIL", "SLV"), ("XOP", "USO"), ("COPX", "CPER"), ("HUI", "GCF")):
        a = yh(m); q = np.log(a.adj).diff(); e = beta_resid(np.log(yh(f).adj).diff().reindex(q.index), q); x = (e / e.rolling(250, min_periods=60).std().shift(1)).clip(-4, 4).rolling(5).mean(); v = q.ewm(halflife=20).std(); o = np.log(a.open); l = np.log(a.adj); y = (l.shift(-6) - l.shift(-1) if m == "GCF" else o.shift(-6) - o.shift(-1)) / v; y = y.where(y.abs() < 15); k = x.index < "2007-01-01" if m == "GCF" else x.index > "1900"; P[m] = (x[k], y[k], x.index[k])
    pooled("N1r", P)
def n4c():
    A = pd.read_parquet(f"{RAW}/allcoins/coins.parquet"); assert A.date.max() < END; A = A[A.s != "BTCUSDT"].sort_values(["s", "date"]); k = (A.groupby("s").date.diff().dt.days >= 3).groupby(A.s).cumsum(); A["s"] = A.s + k.map(lambda i: f"#{i}" if i else ""); C, V_ = A.pivot(index="date", columns="s", values="c"), A.pivot(index="date", columns="s", values="qv"); top = V_.rolling(30, min_periods=20).mean().rank(axis=1, ascending=False) <= 30; P = {}
    for s in C:
        c = C[s].dropna()
        if len(c) < 400: continue
        a, z = trend_book(c); l = np.log(c); v = l.diff().ewm(halflife=20).std(); x = (z - a).where(top[s].reindex(c.index)); P[s] = (x, (l.shift(-5) - l) / v, c.index)
    pooled("N4c", P)
def n4e():
    Q = pd.read_csv(f"{RAW}/etf22.csv", index_col=0, parse_dates=True); assert Q.index.max() < END; P = {}
    for s in Q:
        c = Q[s].dropna(); a, z = trend_book(c); l = np.log(c); P[s] = (z - a, (l.shift(-6) - l.shift(-1)) / l.diff().ewm(halflife=20).std(), c.index)
    pooled("N4e", P)
def R_gold():
    import run as R; g, days, _ = R.gold_long(); return g, days
def m4(): r, _, _ = money(px6(), lambda h, q: np.where(on_signal(q), np.where(x4().reindex(q.index, method="ffill", limit=2).values < 0, .5, 1.), 0.), "2018-01-01"); save("M4", r)


# ------------------------------------------------------------ amendment 2: trying to break the trend-fund clue
def coin_table():
    A = pd.read_parquet(f"{RAW}/allcoins/coins.parquet"); assert A.date.max() < END; A = A.sort_values(["s", "date"]); k = (A.groupby("s").date.diff().dt.days >= 3).groupby(A.s).cumsum(); A["s"] = A.s + k.map(lambda i: f"#{i}" if i else ""); full = pd.date_range(A.date.min(), "2025-06-30"); return A.pivot(index="date", columns="s", values="c").reindex(full), A.pivot(index="date", columns="s", values="qv").reindex(full)
def clue_of(C):
    O = {}
    for s in C:
        c = C[s].dropna()
        if len(c) > 260: a, z = trend_book(c); O[s] = z - a
    return pd.DataFrame(O).reindex(C.index)
def m4c():
    C, Q = coin_table(); full = C.index; med = Q.rolling(90, min_periods=90).median(); age = Q.notna().cumsum(); days = pd.date_range("2018-01-01", "2025-06-30"); W = pd.DataFrame(0., days, C.columns)
    for m in pd.date_range("2018-01-01", "2025-06-01", freq="MS"): y = m - D; v = med.loc[y].where((age.loc[y] >= 200) & Q.loc[y].notna()).dropna().nlargest(30); W.loc[(days >= m) & (days < m + pd.offsets.MonthBegin(1)), v.index] = 1 / max(len(v), 1)
    u = W.columns[(W > 0).any()]; W, C = W[u], C[u]; x = clue_of(C).reindex(columns=u).values.T; dec = C.notna().values.T; px = C.ffill().values.T; on = np.zeros(px.shape, bool); on[:, 30:] = px[:, 30:] > px[:, :-30]; f = on * np.where(x < 0, .5, 1.); old = F.CFG["btc"]["fee"]; F.CFG["btc"]["fee"] = .0015
    def go(s, cm):
        V.signal = lambda rule, a, y: s
        try: N = V.leg("btc", px, dec, np.full(px.shape, .03 / 365), np.zeros(px.shape), "A0", cm, band=.2, cap=CAP, on_change=True)[1]
        finally: V.signal = BASE
        return pd.DataFrame(N.T, full, u)
    a, b, a2, b2 = go(on.astype(float), 1), go(f, 1), go(on.astype(float), 2), go(f, 2); F.CFG["btc"]["fee"] = old; P = lambda N: (N.reindex(days).fillna(0) * W).sum(axis=1); r = gain_stats(P(a), P(b), days, (P(a2), P(b2))); g = [P1.gain(a[s].reindex(days)[W[s] > 0].values, b[s].reindex(days)[W[s] > 0].values) for s in u if (W[s] > 0).sum() > 180]; r["coins"] = len(u); r["coins_better"] = f"{sum(v > 0 for v in g)}/{len(g)}"; save("M4c", r)
def m4e():
    px = pd.read_csv(f"{RAW}/etf22b.csv", index_col=0, parse_dates=True).sort_index(); assert px.index.max() < END; px = px.ffill(limit=5); r = px.pct_change(); m50, m200 = px.rolling(50).mean(), px.rolling(200).mean(); ok = m200.notna(); iv = (1 / r.rolling(60).std()).where(ok); w0 = (iv.div(iv.sum(axis=1), axis=0) * ((m50 > m200) & ok)).fillna(0); x = clue_of(px).reindex(columns=px.columns); w1 = w0 * np.where(x < 0, .5, 1.); import correct as C; ir = C.P_ir(px.index); RR = r.fillna(0).values
    def ret(w, c): h = w.shift(2).fillna(0).values; s = pd.Series((h * RR).sum(1) - np.abs(np.diff(h, axis=0, prepend=h[:1])).sum(1) * c + (1 - h.sum(1)) * ir, px.index)["2008-01-01":]; return s.reindex(pd.date_range(s.index[0], s.index[-1])).fillna(0)
    a = ret(w0, .001); save("M4e", gain_stats(a, ret(w1, .001), a.index, (ret(w0, .002), ret(w1, .002))))
def m3():
    x = x3(); g, days = R_gold(); f = x.reindex(days, method="ffill", limit=6).shift(1); w = np.where(f < 0, .5, 1.); on = BASE("A0", "gold", R_px()[None])[0] > 0; w = np.where(on, w, 0.); a, b, a2, b2 = g(None, 1), g(w, 1), g(None, 2), g(w, 2); k = slice("2006-01-01", None); save("M3", gain_stats(a[k], b[k], a[k].index, (a2[k], b2[k])))
def R_px():
    import run as R; g, days, q = R.gold_long(); return q.reindex(days).ffill().values
def m1():
    """Version 1's gold account, half size while the miners' clue is negative (known after the New York close, used at the next decision)."""
    x = x1(); g, days = R_gold(); f = x.reindex(days, method="ffill", limit=6).shift(1); w = np.where(BASE("A0", "gold", R_px()[None])[0] > 0, np.where(f < 0, .5, 1.), 0.); a, b, a2, b2 = g(None, 1), g(w, 1), g(None, 2), g(w, 2); k = slice("2008-01-01", None); save("M1", gain_stats(a[k], b[k], a[k].index, (a2[k], b2[k])))
def n4x():
    C, Q = coin_table(); top = Q.rolling(30, min_periods=20).mean().rank(axis=1, ascending=False) <= 30; x = clue_of(C).reindex(columns=C.columns); l = np.log(C); y = (l.shift(-5) - l) / l.diff().ewm(halflife=20).std(); k = top & x.notna() & y.notna(); x, y = x.where(k), y.where(k); x = x.sub(x.mean(axis=1), axis=0)["2018-04-01":]; y = y.sub(y.mean(axis=1), axis=0)["2018-04-01":]; pooled("N4x", {s: (x[s], y[s], x.index) for s in x})


def shifts(part):
    """300 placebo clues: the same clue moved in time by at least 60 days, so its size and turnover stay and its timing goes."""
    p = px6(); x = x4()["2018-01-01":]; g = np.random.default_rng(97); K = g.integers(60, len(x) - 60, 300)[part::3]; a = books(p)["2018-01-01":END - D]; O = []
    for k in K:
        s = pd.Series(np.roll(x.values, k), x.index); b = books(p, lambda h, q: np.where(on_signal(q), np.where(s.reindex(q.index, method="ffill", limit=2).values < 0, .5, 1.), 0.))["2018-01-01":END - D]; O.append(P1.gain(a.values, b.values))
    json.dump(O, open(f"/tmp/e8/shift{part}.json", "w")); print(part, np.mean(O))
def sh0(): shifts(0)
def sh1(): shifts(1)
def sh2(): shifts(2)
def checks():
    p = px6(); x = x4(); y = btc_from(x.index); r = {}; O = np.concatenate([json.load(open(f"/tmp/e8/shift{i}.json")) for i in range(3)]); real = json.load(open(f"{HERE}/out/M4.json"))["gain"]; r["shifted_clue"] = dict(n=len(O), average=O.mean(), sd=O.std(), share_as_good_as_real=float((O >= real).mean()))
    a = books(p)["2018-01-01":END - D]; f = lambda c: books(p, lambda h, q: np.where(on_signal(q), np.where(c.reindex(q.index, method="ffill", limit=3).values < 0, .5, 1.), 0.))["2018-01-01":END - D]; r["gain_if_known_n_days_late"] = {n: P1.gain(a.values, f(x.shift(n)).values) for n in (0, 1, 2, 3, 5)}; b = f(x); k = a.index.year != 2020; r["gain_without_2020"] = P1.gain(a[k].values, b[k].values); on = on_signal(p[p.index.hour == 0]); q0 = p[p.index.hour == 0]; r["half_size_share_of_trend_days"] = float((x.reindex(q0.index[on]).dropna()["2018-01-01":] < 0).mean())
    s = store("y_btc", "close"); s.index = s.index.normalize(); B = btc_day(); s = pd.concat([s[s.index < B.index[0]], B]); l = np.log(s); e = l.diff(); v = np.sqrt((e ** 2).ewm(halflife=20, min_periods=60).mean()); Y = (l.shift(-5) - l)["2017-09-01":]
    one = lambda k: (np.tanh((l - l.shift(k - 5)) / (v * k ** .5)) - np.tanh((l - l.shift(k)) / (v * k ** .5))).reindex(Y.index); r["one_look_back"] = {k: rho(one(k).values, Y.values)[0] for k in (10, 15, 21, 30, 42, 63, 90, 126, 180, 252, 330)}
    Z_ = pd.DataFrame(dict(m5=(l - l.shift(5)) / v, v=np.log(v), t=(l - l.shift(30)) / v, t2=(l - l.shift(120)) / v)).reindex(x.index); ok = Z_.notna().all(axis=1).values & np.isfinite(y); rk = lambda q: st.rankdata(q) - ok.sum() / 2; A = np.c_[np.ones(ok.sum()), np.apply_along_axis(rk, 0, Z_[ok].values)]; res = lambda q: rk(q) - A @ np.linalg.lstsq(A, rk(q), rcond=None)[0]; r["after_removing_recent_move_volatility_trend"] = block_rho(res(x.values[ok]), res(y[ok]), x.index[ok]); on2 = (l > l.shift(30)).reindex(x.index).values; r["trend_on"] = block_rho(x.values[on2], y[on2], x.index[on2]); r["trend_off"] = block_rho(x.values[~on2], y[~on2], x.index[~on2]); r["by_horizon_days"] = {h: rho(x.values, btc_from(x.index, 24 * h))[0] for h in (1, 2, 5, 10, 20)}; save("check_trendfunds", r)
OLD = {"CLF": 1, "HOF": 0, "NGF": 1, "6EF": 1, "6JF": 1, "6BF": 1, "6AF": 1, "ZNF": 1, "ZBF": 1, "ESF": 1, "NQF": 1, "GSPC": 1, "N225": 1, "FTSE": 0, "GDAXI": 0, "HSI": 0, "AXJO": 0, "SIF": 0, "HGF": 0, "ZCF": 0, "ZSF": 0, "ZWF": 0, "KCF": 0, "SBF": 0, "CTF": 0, "LEF": 0}          # 1 = covered by the 22 funds from 2007
def fresh(K):
    P = {}
    for s, covered in OLD.items():
        c = yh(s).close; c = c[c > 0]; a, z = trend_book(c, K); l = np.log(c); y = ((l.shift(-6) - l.shift(-1)) / l.diff().ewm(halflife=20).std()); y = y.where(y.abs() < 15); k = c.index < "2007-01-01" if covered else c.index > "1900"; P[s] = ((z - a)[k], y[k], c.index[k])
    return P
def n4f(): pooled("N4f", fresh((21, 63, 126, 252)))
def n4s():
    A, B = fresh((21, 63, 126, 252)), fresh((30, 42, 90, 180)); X = []
    for s in A:
        x, y, t = (np.asarray(v) for v in A[s]); x = x.astype(float); w = np.asarray(B[s][0], float); y = y.astype(float); k = np.isfinite(x) & np.isfinite(y) & np.isfinite(w); r = lambda v: (st.rankdata(v[k]) / k.sum() - .5) * 12 ** .5; X.append(pd.DataFrame(dict(a=r(x) * r(y), b=r(w) * r(y), t=pd.DatetimeIndex(t)[k])))
    X = pd.concat(X); m = X.groupby(X.t.dt.strftime("%Y%m"))[["a", "b"]].agg(["sum", "count"]); S = m.values; g = np.random.default_rng(98); i = g.integers(0, len(S), (5000, len(S))); q = S[i].sum(1); d = q[:, 0] / q[:, 1] - q[:, 2] / q[:, 3]; o = S.sum(0); ra, rb = o[0] / o[1], o[2] / o[3]; h = X.t < X.t.median(); hv = [float((X[c].a - X[c].b).mean()) for c in (h, ~h)]
    save("N4s", dict(n=len(X), rho_trend_look_backs=ra, rho_other_look_backs=rb, difference=ra - rb, se=d.std(), p=float((d - d.mean() >= ra - rb).mean()), halves=hv))


def holm():
    for name, N in (("holm", [f"N{i}" for i in range(1, 11)] + ["N1r", "N4c", "N4e", "N10b", "N4x", "N4f", "N4s"]), ("holm_money", ["M1", "M3", "M4", "M4c", "M4e"])):
        q = sorted((json.load(open(f"{HERE}/out/{n}.json"))["p"], n) for n in N); m = 0; r = {}
        for i, (p, n) in enumerate(q): m = max(m, min(1, p * (len(q) - i))); r[n] = dict(p=p, holm=m)
        save(name, r)
if __name__ == "__main__": globals()[sys.argv[1]]()
