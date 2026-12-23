"""BOTTLENECK-1 step 1, descriptive: do the eight failures share one cause? usage: step1.py timeline|value|speed|breadth|others"""
from base import *


def clue_series():
    """The 22 clues, each indexed by the time it is known. Returns (Bitcoin, gold)."""
    s, u = kl("spot"), kl("um"); at0 = lambda x: x[x.index.hour == 0].dropna(); us = lambda x: x.set_axis(x.index + D); d = lambda x: x.diff(); r = lambda x: x.rolling(24, min_periods=20).sum(); e = pd.read_csv(f"{RAW}/exflow.csv"); e.index = pd.to_datetime(e.time.str[:10]) + 2 * D; e = e.iloc[:, 1:].astype(float); oi = pd.read_csv(f"{RAW}/um_metrics.csv", index_col=0, parse_dates=True).oi; oi = np.log(oi[oi > 0]).resample("D").first(); sk = skew(); fu = store("b_btc_funding_8h_v", "funding_rate_8h").rolling(3).mean(); L = liqs(); L = np.log(L.rolling("24h").sum() + 1)
    B = {"spot buying pressure": at0(r(s.b) / r(s.v)), "futures buying pressure": at0(r(u.b) / r(u.v)), "open interest change": d(oi), "funding change": d(fu[fu.index.hour == 0]), "liquidations change": d(at0(L)), "coins sent to exchanges": (e.FlowInExNtv - e.FlowOutExNtv) / e.SplyExNtv, "option skew change": d(sk.rr), "option volatility change": d(np.log(sk.atm)), "US shares": us(np.log(yh("SPY").adj).diff()), "dollar change": us(np.log(yh("DX-Y.NYB").close).diff()), "fear index change": us(np.log(yh("VIX").close).diff()), "Bitcoin stocks, own part": us(miners().mean(axis=1))}
    g = yh("GLD").adj; q = np.log(g).diff(); ow = lambda s: beta_resid(np.log(yh(s).adj).diff(), q); cot = store("c_gold_cot", next(c for c in csv.DictReader(gzip.open(f"{STORE}/c_gold_cot.csv.gz", "rt")).fieldnames if "net" in c.lower() or "long" in c.lower()))
    G = {"dollar change": np.log(yh("DX-Y.NYB").close).diff(), "10-year yield change": yh("TNX").close.diff(), "inflation bonds": np.log(yh("TIP").adj).diff(), "US shares": np.log(yh("SPY").adj).diff(), "fear index change": np.log(yh("VIX").close).diff(), "gold option volatility change": np.log(yh("GVZ").close).diff(), "gold miners, own part": ow("GDX"), "silver, own part": ow("SLV"), "gold fund volume": np.log(yh("GLD").volume / yh("GLD").volume.rolling(20).mean()), "speculator positions change": cot.diff()}
    return B, G
def timeline():
    """When does each clue line up with the price: before, at the same time, or after?"""
    def table(X, px):
        l = np.log(px); O = {}
        for n, x in X.items():
            x = x.dropna(); x = x[~x.index.duplicated(keep="last")].reindex(l.index, method="ffill", limit=4); f = lambda a, b: rho(x.values, (l.shift(-b) - l.shift(-a)).values)[0]
            O[n] = {"5 days before": f(-6, -1), "same day": f(-1, 0), "next day": f(0, 1), "next 5 days": f(0, 5), "next 20 days": f(0, 20), "n": int(x.notna().sum()), "largest rho luck gives at 5 days": 2 / (x.notna().sum() / 5) ** .5}
        o = pd.DataFrame(O).T.abs(); return dict(clues=O, average_size={k: o[k].mean() for k in o.columns[:5]}, beyond_luck_at_5_days=[n for n in O if abs(O[n]["next 5 days"]) > O[n]["largest rho luck gives at 5 days"]])
    B, G = clue_series()
    save("d1_timeline", dict(bitcoin=table(B, btc_day()["2019-01-01":]), gold=table(G, yh("GLD").adj)))


def value():
    """What would each missing ability be worth? Daily rule, no sizing, 0.17% per trade side for gold and 0.08% for Bitcoin."""
    O = {}
    for a, px, on, c, py in (("bitcoin", btc_day()["2019-06-01":], None, .0008, 365), ("gold", yh("GLD").adj["2005-10-01":], None, .0017, 252)):
        r = px.pct_change().fillna(0).values; s = (px / px.shift(30) > 1).values if a == "bitcoin" else (px.rolling(35).mean() > px.rolling(138).mean()).values       # 50 / 200 calendar days
        s = s.astype(float); n = len(s); yrs = n / py; perf = lambda w: 100 * (np.r_[0, w[:-1]] * r - np.abs(np.diff(w, prepend=0)) * c).sum() / yrs; ch = np.flatnonzero(np.diff(np.r_[0, s, 0]) != 0); E = list(zip(ch[::2], ch[1::2])); lr = np.log(px.values); ret = np.array([lr[min(j, n - 1)] - lr[i] for i, j in E]); base = perf(s); early, late, both = {}, {}, {}
        for k in (1, 2, 3, 5, 10):
            w = s.copy(); z = s.copy()
            for i, j in E: w[max(0, i - k):i] = 1; z[max(i, j - k):j] = 0
            early[k] = perf(w) - base; late[k] = perf(z) - base; both[k] = perf(w * (z == s) + 0 * w) - base
        skip = {}
        for acc in (.55, .6, .7, 1.):       # leaves out each losing trade with chance acc and each winner with chance 1 - acc
            g = np.random.default_rng(5); m = []
            for _ in range(400):
                w = np.zeros(n)
                for (i, j), v in zip(E, ret):
                    if g.random() < (1 - acc if v <= 0 else acc): w[i:j] = 1
                m.append(perf(w))
            skip[acc] = np.mean(m) - base
        ks = np.arange(.5, 1.001, .01); w1 = [perf(np.isin(np.arange(n), np.arange(i, j)).astype(float)) for i, j in E]; ex = [sum(((1 - q) if v <= 0 else q) * p for p, v in zip(w1, ret)) - base for q in ks]; even = float(ks[np.argmax(np.array(ex) >= 0)])
        big = [(i, j) for (i, j), v in zip(E, ret) if v > np.quantile(ret, .8)]; before = [(lr[i] - lr[max(0, i - 60):i + 1].min()) / max(lr[i:j + 1].max() - lr[max(0, i - 60):i + 1].min(), 1e-9) for i, j in big]
        O[a] = dict(points_a_year_now=base, trades=len(E), trades_a_year=len(E) / yrs, losing_trades_pct=100 * (ret <= 0).mean(), top5_share_of_profit_pct=100 * np.sort(ret)[-5:].sum() / ret.sum(), buy_n_days_earlier=early, sell_n_days_earlier=late, both=both, avoid_losers_with_this_accuracy=skip, accuracy_needed_to_break_even=even, share_of_big_rise_gone_before_buying_pct=100 * float(np.median(before)), share_given_back_at_the_end_pct=100 * float(np.median([(lr[i:j + 1].max() - lr[min(j, n - 1)]) / max(lr[i:j + 1].max() - lr[max(0, i - 60):i + 1].min(), 1e-9) for i, j in big])))
    save("d2_value", O)


def hmm(r, it=300, stay=0.):
    """Two hidden states with different average return, same volatility. r: returns in volatility units."""
    m = np.array([.12, -.05]); P = np.array([[.98, .02], [.02, .98]])
    for _ in range(it):
        f = np.exp(-.5 * (r[:, None] - m) ** 2); a = np.zeros((len(r), 2)); b = np.ones((len(r), 2)); a[0] = .5 * f[0]; a[0] /= a[0].sum()
        for t in range(1, len(r)): a[t] = (a[t - 1] @ P) * f[t]; a[t] /= a[t].sum()
        for t in range(len(r) - 2, -1, -1): b[t] = P @ (f[t + 1] * b[t + 1]); b[t] /= b[t].sum()
        g = a * b; g /= g.sum(1, keepdims=True); X = a[:-1, :, None] * P * (f[1:] * b[1:])[:, None, :]; X /= X.sum((1, 2), keepdims=True); P = X.sum(0) / X.sum((0, 2))[:, None]; q = np.maximum(np.diag(P), stay); P = np.array([[q[0], 1 - q[0]], [1 - q[1], q[1]]]); m = (g * r[:, None]).sum(0) / g.sum(0)
    return m, P
def speed():
    """How fast could ANY price-only rule notice a trend? Made-up market with the real market's trend strength; the best possible rule is known there."""
    O = {}; g = np.random.default_rng(7)
    for a, px, k, py in (("bitcoin", btc_day()["2017-09-01":], 30, 365), ("gold", yh("GLD").adj, 138, 252)):
        r = np.log(px).diff().dropna(); v = np.sqrt((r ** 2).ewm(halflife=20).mean()).shift(1); z = (r / v).iloc[60:].clip(-5, 5).values; z = z / z.std(); m, P = hmm(z)
        if m[0] < m[1]: m, P = m[::-1], P[::-1, ::-1]
        N, T = 1500, 3000; s = np.zeros((T, N), int); s[0] = g.random(N) < .5; stay = np.array([P[0, 0], P[1, 1]])
        for t in range(1, T): s[t] = np.where(g.random(N) < stay[s[t - 1]], s[t - 1], 1 - s[t - 1])
        x = m[s] + g.normal(size=(T, N)); cs = np.cumsum(x, 0)
        def bayes(dp=0.):
            """dp: strength of an outside clue seen each day at the close: average distance between the two states in noise units."""
            p = np.full(N, .5); out = np.zeros((T, N)); e = dp * (s == 0) + g.normal(size=(T, N))
            for t in range(T):
                q = p * P[0, 0] + (1 - p) * P[1, 0]; lr = np.exp((m[0] - m[1]) * x[t] - (m[0] ** 2 - m[1] ** 2) / 2 + (dp * e[t] - dp * dp / 2)); p = q * lr / (q * lr + 1 - q); out[t] = p
            return out
        def score(w): y = w[250:-1] * x[251:]; return float((y.mean(0) / (y.std(0) + 1e-12)).mean() * py ** .5)
        def held(w): u = s[250:] == 0; q = w[250:] > .5; return [100 * float(q[u].mean()), 100 * float(q[~u].mean())]
        def cut(p): return max(((p > c).astype(float) for c in np.arange(0, 1, .05)), key=score)          # best cut-off for this made-up market
        rule = np.zeros((T, N)); rule[k:] = cs[k:] > cs[:-k]; R = {"always in": np.ones((T, N)), "MINT's rule": rule, "best possible with prices only": cut(bayes()), "perfect knowledge of the state": np.r_[(s[1:] == 0).astype(float), np.zeros((1, N))]}
        for dp in (.1, .2, .4, .8): R[f"prices plus an outside clue of strength {dp}"] = cut(bayes(dp))
        O[a] = dict(state_drift_per_day_in_vol_units=m.tolist(), average_length_days=[1 / (1 - P[0, 0]), 1 / (1 - P[1, 1])], sharpe={n: score(w) for n, w in R.items()}, in_the_market_pct_during_rise_and_otherwise={n: held(w) for n, w in R.items()}, how_often_the_clue_alone_is_right_on_one_day_pct={dp: 100 * float(norm.cdf(dp / 2)) for dp in (.1, .2, .4, .8)})
    save("d3_speed", O)


def breadth():
    """How many separate bets a year, and what a clue of a given strength is worth and takes to prove."""
    O = {}
    for rhoo in (.03, .05, .1):
        for n in (12, 50, 250, 1000, 5000): O[f"clue {rhoo}, {n} separate bets a year"] = dict(sharpe=rhoo * n ** .5, years_to_prove=(2.49 / (rhoo * n ** .5)) ** 2)
    save("d4_breadth", O)


def others():
    """Positive control: does the method find late reaction where it should exist? Ten coins after Bitcoin's hour."""
    import correct as C                                     # recovery's coin reader
    b = np.log(kl("spot").c); m = b.diff(); O = {}
    for c in "ETH SOL XRP DOGE ADA LTC LINK BCH AVAX DOT".split():
        l = np.log(C.coin1h(c)); r = l.diff().reindex(m.index); e = beta_resid(r, m, 24 * 60); k = r.notna(); O[c] = {"same hour": rho(m[k].values, r[k].values)[0], "next hour": rho(m[k].values, r.shift(-1)[k].values)[0], "next hour, after the coin's own move": rho(m[k].values, (r.shift(-1) - beta_resid(r.shift(-1), r, 24 * 60) * 0)[k].values)[0]}; big = (m.abs() > 3 * m.rolling(24 * 30).std()) & k; O[c]["next-hour move after a big Bitcoin hour, %"] = 100 * float((np.sign(m) * r.shift(-1))[big].mean()); O[c]["n big"] = int(big.sum())
    save("d5_others", O)
if __name__ == "__main__": globals()[sys.argv[1]]()
