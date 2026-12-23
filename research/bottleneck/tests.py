"""BOTTLENECK-1 registered tests (PREREG_BOTTLENECK1.md). usage: tests.py n1|...|n10|holm"""
from base import *
import diagnose as G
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
    x = X.reindex(px.index, method="ffill", limit=4); c = x.rolling(5).sum(); z = ((c - c.shift(5).rolling(250, min_periods=60).mean()) / c.shift(5).rolling(250, min_periods=60).std()).clip(-4, 4); ok = on.reindex(px.index).fillna(False) & y.notna() & base.notna().all(axis=1); full = pd.concat([base, z.fillna(0)], axis=1); P = {}
    for n, F_ in (("base", base), ("full", full)):
        p = pd.Series(np.nan, px.index); A, Y, ix = F_.values, y.values, px.index
        for a in pd.date_range(start, END, freq="365D"):
            tr = (ok & (ix < a - 20 * D)).values; te = (ok & (ix >= a) & (ix < a + 365 * D)).values
            if te.any(): mu, sg = A[tr].mean(0), A[tr].std(0) + 1e-9; m = LogisticRegression(C=.05, max_iter=2000).fit((A[tr] - mu) / sg, Y[tr]); p[te] = m.predict_proba((A[te] - mu) / sg)[:, 1]
        P[n] = p
    k = P["full"].notna(); yy = y[k]; ll = lambda p: -(yy * np.log(p) + (1 - yy) * np.log(1 - p)).values; auc = lambda p: float(st.mannwhitneyu(p[yy == 1], p[yy == 0]).statistic / ((yy == 1).sum() * (yy == 0).sum())); s = loss_stats(ll(P["base"][k]), ll(P["full"][k])); s.update(events_pct=100 * yy.mean(), auc=[auc(P["base"][k]), auc(P["full"][k])], first=str(yy.index[0])[:10]); a = z[k].abs() > 2; s["count_of_alarms_auc"] = auc(a.sum(axis=1)); save(name, s)
def clues(asset):
    cap = {}; old = G.save; G.save = lambda n, r: None; ot = np.isfinite                      # the same clue series as step 1
    src = open(G.__file__).read(); body = src[src.index("    s, u = kl("):src.index('    save("d1_timeline"')]; ns = dict(globals()); exec("def f():\n" + body + "\n    return B, G", ns); B, g = ns["f"](); G.save = old; return pd.DataFrame({k: v[~v.index.duplicated(keep="last")] for k, v in (B if asset == "btc" else g).items()})
def n7():
    p = yh("GLD").adj; warn("N7", p, p.rolling(35).mean() > p.rolling(138).mean(), clues("gold"), "2010-01-01")
def n8(): p = btc_day(); warn("N8", p, p > p.shift(30), clues("btc"), "2021-07-01")


def n10():
    s = store("y_btc", "close"); s.index = s.index.normalize(); p = px6(); g = np.random.default_rng(8); fits = {}
    for y in range(2018, 2026):
        q = s[s.index < f"{y}-01-01"]; r = np.log(q).diff().dropna(); v = np.sqrt((r ** 2).ewm(halflife=20).mean()).shift(1); z = (r / v).iloc[60:].clip(-5, 5).values; sd = z.std(); m, P = G.hmm(z / sd, 100)
        if m[0] < m[1]: m, P = m[::-1], P[::-1, ::-1]
        T, N = 1500, 400; x = np.zeros((T, N)); w = np.zeros((T, N)); c = g.random(N) < .5; pr = np.full(N, .5)
        for t in range(T): c = np.where(g.random(N) < np.where(c, P[0, 0], P[1, 1]), c, ~c); x[t] = np.where(c, m[0], m[1]) + g.normal(size=N); k = pr * P[0, 0] + (1 - pr) * P[1, 0]; lr = np.exp((m[0] - m[1]) * x[t] - (m[0] ** 2 - m[1] ** 2) / 2); pr = k * lr / (k * lr + 1 - k); w[t] = pr
        f = lambda c0: ((w[:-1] > c0) * x[1:]).mean() / (((w[:-1] > c0) * x[1:]).std() + 1e-9); cut = max(np.arange(.05, .95, .05), key=f); fits[y] = (m, P, sd, float(cut))
    held = []
    def sig(h, q):
        l = np.log(q); r = l.diff(); v = np.sqrt((r ** 2).ewm(halflife=20).mean()).shift(1); z = (r / v).clip(-5, 5).values; pr, o = .5, np.zeros(len(q))
        for i, t in enumerate(q.index):
            if t.year < 2018: continue
            m, P, sd, cut = fits[t.year]; k = pr * P[0, 0] + (1 - pr) * P[1, 0]; e = z[i] / sd if np.isfinite(z[i]) else 0.; lr = np.exp((m[0] - m[1]) * e - (m[0] ** 2 - m[1] ** 2) / 2); pr = k * lr / (k * lr + 1 - k); o[i] = pr > cut
        held.append((o[q.index.year >= 2018].mean(), on_signal(q)[q.index.year >= 2018].mean(), np.abs(np.diff(o)).sum())); return o
    r, _, _ = money(p, sig, "2018-01-01"); r["fits"] = {y: [*map(float, m), P[0, 0], P[1, 1], c] for y, (m, P, _, c) in fits.items()}; r["share_in_market_new_old_and_changes"] = np.mean(held, 0).tolist(); save("N10", r)
def holm():
    N = [f"N{i}" for i in range(1, 11)]; q = sorted((json.load(open(f"{HERE}/out/{n}.json"))["p"], n) for n in N); m = 0; r = {}
    for i, (p, n) in enumerate(q): m = max(m, min(1, p * (len(q) - i))); r[n] = dict(p=p, holm=m)
    save("holm", r)
if __name__ == "__main__": globals()[sys.argv[1]]()
