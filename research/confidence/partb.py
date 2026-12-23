"""CONF-1 parts B and C. usage: partb.py btc | gold | planted_btc | c1 | c2 | c3"""
from base4 import *
S0 = {"btc": "2018-01-01", "gold": "2018-01-01"}
def lvl(z, th=.5, k=.25): return np.where(z > th, 1 + k, np.where(z < -th, 1 - k, 1.))
def at(s, ix, limit): return s.reindex(s.index.union(ix)).ffill(limit=limit).reindex(ix).values
def tone_btc(q, col="tone"): t = gdelt("btc")[col]; t.index = t.index + D + pd.Timedelta(hours=6); return pd.Series(t).reindex(q.index, method="ffill", tolerance=2 * D).fillna(0).values
def fixed_avg(q, ppy=365, tgt=.4, on=None):
    """Average size of the volatility-sized rule on past invested days only."""
    r = q.pct_change() ** 2; v = r.ewm(alpha=1 - F.LAM, min_periods=30).mean() ** .5; s = np.minimum(np.minimum(tgt / (v * ppy ** .5), 1), CAP); on = on_signal(q) if on is None else on; e = s.where(on > 0).expanding(60).mean().shift(1).ffill(); return np.nan_to_num(np.round(e.values, 2), nan=.5)
def feats_btc(q):
    """Everything known at each decision of one book."""
    l = np.log(q); r = l.diff(); v = (r ** 2).ewm(alpha=1 - F.LAM, min_periods=30).mean() ** .5; X = pd.DataFrame(index=q.index); X["trend"] = (l - l.shift(30)) / (v * 30 ** .5); X["week"] = (l - l.shift(7)) / (v * 7 ** .5); X["vol"] = np.log(v)
    m = X.index.normalize(); A = skew().atm; X["iv_ratio"] = np.log(at(A, m, 3) / (r.rolling(20).std().values * ann)); X["skew"] = at(skew().rr, m, 3); X["tone"] = tone_btc(q); X["news"] = tone_btc(q, "news")
    e = pd.read_csv(f"{RAW}/exflow.csv"); e.index = pd.to_datetime(e.time.str[:10]) + 2 * D; X["exflow"] = at(zz(((e.FlowInExNtv - e.FlowOutExNtv).rolling(7).sum() / e.SplyExNtv).astype(float)), m, 3)
    f = pd.read_parquet(f"{T3}/funding.parquet"); f = f[f.s == "BTCUSDT"]; f = f.set_index(pd.to_datetime(f.t, unit="s")).f.sort_index().rolling("7D").mean(); X["funding"] = f.reindex(X.index, method="ffill", tolerance=2 * D).values; vx = store("y_vix", "close"); vx = pd.concat([yh("VIX").close.rename(lambda t: t + D)[:"2014-01-01"], vx]).sort_index(); X["vix"] = np.log(vx.reindex(X.index, method="ffill", tolerance=5 * D)).values
    on = on_signal(q); c = np.zeros(len(q))
    for i in range(1, len(q)): c[i] = c[i - 1] + 1 if on[i] else 0
    X["age"] = np.log1p(c); y = (l.shift(-5) - l) / (v * 5 ** .5); return X, on, y, v
def model(X, on, y, v, lead=0, cost=.001, start=2018, strength=.25, C=None):
    """Yearly refits of a heavily shrunk linear model on invested days only; multiplier in steps of 0.25."""
    m = np.ones(len(X)); pred = np.full(len(X), np.nan); yr = X.index.year; ok = (on > 0) & np.isfinite(y.values); cols = X.columns
    for t in range(start, 2026):
        tr = ok & (X.index < pd.Timestamp(f"{t}-01-01") - (6 + 5 * lead + (lead > 0)) * D); te = yr == t
        if tr.sum() < 150: continue
        mu, sd = X[tr].mean(), X[tr].std() + 1e-9; Z = ((X - mu) / sd).clip(-3, 3).fillna(0).values; Y = y.values[tr].clip(-4, 4); n = tr.sum() / 5; A = Z[tr].T @ Z[tr] + 5 * len(cols) * 5 * np.eye(len(cols)); b = np.linalg.solve(A, Z[tr].T @ (Y - Y.mean())); pt = Y.mean() + Z[tr] @ b; p = Y.mean() + Z[te] @ b; pred[te] = p; bad = p * v.values[te] * 5 ** .5 < cost; bad = bad & np.r_[False, bad[:-1]]; m[te] = np.where(bad, 0., np.clip(np.round((1 + (p - pt.mean()) / (pt.std() + 1e-9) * strength) * 4) / 4, .5, 1.5))
    return m, pred
def btc():
    p = px6(); s = S0["btc"]; fx = lambda h, q: fixed_avg(q); nw = lambda th=.5, k=.25, sg=1: (lambda h, q: lvl(sg * tone_btc(q), th, k)); PR = {}
    def full(k):
        def f(h, q): X, on, y, v = feats_btc(q); m, pr = model(X, on, y, v, strength=k); PR[h] = pd.DataFrame(dict(p=pr, y=y.values, on=on, m=m), q.index); return m
        return f
    R = {"1 trend, fixed size": (None, fx), "2 fixed size plus news": (nw(), fx), "3 trend, volatility sizing (today)": (None, None), "4 volatility sizing plus news": (nw(), None), "5 full confidence model": (full(.25), None)}; B = {}; B2 = {}
    for k, (m, f) in R.items(): B[k], _ = btc_books(p, m, f); B2[k], _ = btc_books(p, m, f, cost=2.)
    K = list(R); O = dict(check_against_real_engine=float(np.corrcoef(books(p)[s:END - D], B[K[2]][s:END - D])[0, 1]))
    for k in K: x = B[k][s:END - D]; O[k] = dict(per_year=100 * 365 * x.mean(), sharpe=x.mean() / x.std() * ann, worst_fall=100 * float(F.maxdd(x.values[None])[0]), by_year={int(y): round(100 * v.sum(), 1) for y, v in x.groupby(x.index.year)})
    O["B2 news on fixed size"] = cmp_(B[K[0]], B[K[1]], s, B2[K[0]], B2[K[1]]); O["volatility sizing against fixed"] = cmp_(B[K[0]], B[K[2]], s); O["B4 news on volatility sizing"] = cmp_(B[K[2]], B[K[3]], s, B2[K[2]], B2[K[3]]); O["B5 full model"] = cmp_(B[K[2]], B[K[4]], s, B2[K[2]], B2[K[4]])
    O["B4 neighbours"] = {n: cmp_(B[K[2]], btc_books(p, nw(*a))[0], s)["gain"] for n, a in {"any news side": (0., .25), "strong news only": (1., .25), "strength 0.1": (.5, .1), "strength 0.5": (.5, .5)}.items()}; O["B5 neighbours"] = {f"strength {k}": cmp_(B[K[2]], btc_books(p, full(k))[0], s)["gain"] for k in (.1, .5)}
    O["opposite news rule (looked at after A1, not a registered test)"] = cmp_(B[K[2]], btc_books(p, nw(.5, .25, -1))[0], s); full_ = pd.concat(PR.values()); e = full_[(full_.on > 0)].dropna(); O["B5 forecast link with result"] = float(st.spearmanr(e.p, e.y)[0]); O["B5 share of invested time at each size"] = (e.m.value_counts(normalize=True).sort_index().round(2)).to_dict(); save("b_btc", O)
def feats_gold(g):
    l = np.log(g); r = l.diff(); v = (r ** 2).ewm(alpha=1 - F.LAM, min_periods=30).mean() ** .5; X = pd.DataFrame(index=g.index); X["trend"] = (l - l.shift(120)) / (v * 120 ** .5); X["week"] = (l - l.shift(5)) / (v * 5 ** .5); X["vol"] = np.log(v); X["iv_ratio"] = np.log(yh("GVZ").close.reindex(g.index).ffill(limit=3) / 100 / (r.rolling(20).std() * 252 ** .5)); N = gdelt("gold").reindex(g.index)
    for c in N: X[c] = N[c]
    X["vix"] = np.log(yh("VIX").close.reindex(g.index).ffill(limit=3)); a = yh("DX-Y.NYB").close; X["dollar"] = zz(np.log(a).diff(20)).reindex(g.index).ffill(limit=3); t = store("f_dfii10", "value"); X["real_yield"] = zz(t.diff(20)).reindex(g.index, method="ffill", tolerance=7 * D).values; on = gold_on(g).astype(float); c = np.zeros(len(g))
    for i in range(1, len(g)): c[i] = c[i - 1] + 1 if on[i] else 0
    X["age"] = np.log1p(c); y = (l.shift(-6) - l.shift(-1)) / (v * 5 ** .5); return X, on, y, v
def gold():
    g = gold_px(); s = S0["gold"]; X, on, y, v = feats_gold(g); T = X.tone.fillna(0).values; fx = fixed_avg(g, 252, .12, pd.Series(on, g.index)); m5, pr = model(X, on, y, v, 1, .0024); one = np.ones(len(g)); R = {"1 trend, fixed size": (one, fx), "2 fixed size plus news": (lvl(T), fx), "3 trend, volatility sizing (today)": (one, None), "4 volatility sizing plus news": (lvl(T), None), "5 full confidence model": (m5, None)}; dd = lambda x: x.reindex(pd.date_range(x.index[0], x.index[-1])).fillna(0); B = {k: dd(gold_book(g, *a)[0]) for k, a in R.items()}; B2 = {k: dd(gold_book(g, *a, cost=2.)[0]) for k, a in R.items()}; K = list(R); O = {}
    for k in K: x = B[k][s:END - D]; O[k] = dict(per_year=100 * 365 * x.mean(), sharpe=x.mean() / x.std() * ann, worst_fall=100 * float(F.maxdd(x.values[None])[0]), by_year={int(t): round(100 * z.sum(), 1) for t, z in x.groupby(x.index.year)})
    O["B2 news on fixed size"] = cmp_(B[K[0]], B[K[1]], s, B2[K[0]], B2[K[1]]); O["volatility sizing against fixed"] = cmp_(B[K[0]], B[K[2]], s); O["B4 news on volatility sizing"] = cmp_(B[K[2]], B[K[3]], s, B2[K[2]], B2[K[3]]); O["B5 full model"] = cmp_(B[K[2]], B[K[4]], s, B2[K[2]], B2[K[4]])
    O["B4 neighbours"] = {n: cmp_(B[K[2]], dd(gold_book(g, lvl(T, *a))[0]), s)["gain"] for n, a in {"any news side": (0., .25), "strong news only": (1., .25), "strength 0.1": (.5, .1), "strength 0.5": (.5, .5)}.items()}; O["B5 neighbours"] = {f"strength {k}": cmp_(B[K[2]], dd(gold_book(g, model(X, on, y, v, 1, .0024, strength=k)[0])[0]), s)["gain"] for k in (.1, .5)}; k = (on > 0) & np.isfinite(pr) & np.isfinite(y.values); O["B5 forecast link with result"] = float(st.spearmanr(pr[k], y.values[k])[0]); O["B5 share of invested time at each size"] = pd.Series(m5[k]).value_counts(normalize=True).sort_index().round(2).to_dict(); save("b_gold", O)
def planted():
    """A made-up news series with a true rank link to the next five days. How often would version 4 pass (raw p < 0.05), and how much would it earn?"""
    p = px6(); q = p[p.index.hour == 6]; s = S0["btc"]; l = np.log(q); v = l.diff().ewm(halflife=20).std(); y = ((l.shift(-5) - l) / (v * 5 ** .5)); yr = (y.rank(pct=True) - .5).fillna(0).values * 3.46; base = btc_books(p)[0]; g = np.random.default_rng(3); O = {}
    for a in (0., .05, .1, .2, .3):
        G = []
        for rep in range(12):
            e = pd.Series(g.normal(size=len(q))).ewm(halflife=2).mean().values; e = e / e.std(); z = pd.Series(a * yr + (1 - a * a) ** .5 * e, q.index); r = cmp_(base, btc_books(p, lambda h, Q: lvl(z.reindex(Q.index, method="ffill").fillna(0).values))[0], s); G.append((r["gain"], r["p"]))
        O[f"true link {a}"] = dict(average_gain=np.mean([x[0] for x in G]), found_share=np.mean([x[1] < .05 for x in G]))
    save("b_planted", O)
def volf():
    """Forecast of the next five days' Bitcoin variance (a day), from past variance and option prices; monthly refits on the past only. Index = midnight."""
    c = kl("spot").c; r2 = (np.log(c).diff() ** 2); rv = r2.groupby((r2.index - pd.Timedelta(hours=1)).normalize()).sum(); rv.index = rv.index + D; d = pd.DataFrame(dict(h1=np.log(rv), h5=np.log(rv.rolling(5).mean()), h22=np.log(rv.rolling(22).mean()), iv=np.log(skew().atm.reindex(rv.index).ffill(limit=3)))); y = np.log(rv.rolling(5).mean().shift(-5)); o = {}
    for nm, cols in (("past", ["h1", "h5", "h22"]), ("with options", ["h1", "h5", "h22", "iv"])):
        e = d.dropna().copy(); Y = y.reindex(e.index); f = pd.Series(np.nan, e.index)
        for m in pd.date_range("2020-01-01", "2025-06-01", freq="MS"):
            tr = (e.index < m - 6 * D) & Y.notna(); te = (e.index >= m) & (e.index < m + pd.offsets.MonthBegin(1)); A = np.c_[np.ones(tr.sum()), e[cols][tr]]; b = np.linalg.lstsq(A, Y[tr], rcond=None)[0]; f[te] = np.exp(np.c_[np.ones(te.sum()), e[cols][te]] @ b + (Y[tr] - A @ b).var() / 2)
        o[nm] = f.dropna()
    return o, np.exp(y)
def tail(x):
    t = x.rolling(10).sum().dropna(); return dict(per_year=100 * 365 * x.mean(), sharpe=x.mean() / x.std() * ann, worst_fall=100 * float(F.maxdd(x.values[None])[0]), worst_5pct_of_10day_results=100 * t[t <= t.quantile(.05)].mean())
def c1():
    p = px6(); f, y = volf(); s = "2020-04-01"; O = {}; base = btc_books(p)[0]; q = {k: QL_(y.reindex(v.index), v) for k, v in f.items()}; O["forecast error, past prices then with options"] = [float(q["past"].mean()), float(q["with options"].mean())]
    for k, v in f.items():
        hi = v > v.expanding(60).quantile(.9).shift(1); g = lambda h, Q, hi=hi: np.where(hi.reindex(Q.index.normalize()).fillna(False).values.astype(bool), .5, 1.); a, S = btc_books(p, g); share = np.mean([S[h][s:].mean() for h in S]) / np.mean([z[s:].mean() for z in btc_books(p)[1].values()]); flat = base * share; O[k] = dict(days_warned_pct=100 * float(hi[s:].mean()), warned_version=tail(a[s:END - D]), same_average_size_without_warning=tail(flat[s:END - D]), today=tail(base[s:END - D]), against_today=cmp_(base, a, s))
    save("c1_warning", O)
QL_ = lambda y, f: (y / f - np.log(y / f) - 1).dropna()
def releases(): return pd.DatetimeIndex(sorted(sum((list(store(f"e_{n}_release", c).index) for n, c in (("cpi", "ref_month"), ("nfp", "ref_month"), ("fomc", "hhmm_ny"))), [])))
def c2():
    p = px6(); s = "2018-01-01"; E = releases()
    def g(h, Q): t = Q.index.values; i = np.searchsorted(E.values, t); nx = np.where(i < len(E), E.values[np.minimum(i, len(E) - 1)], np.datetime64("2100-01-01")); return np.where((nx - t) <= np.timedelta64(24, "h"), .5, 1.)     # each book's last decision before the release, until its next one
    base = btc_books(p)[0]; O = dict(releases=len(E[E >= s]), bitcoin=cmp_(base, btc_books(p, g)[0], s)); x = gold_px(); dd = lambda v: v.reindex(pd.date_range(v.index[0], v.index[-1])).fillna(0); days = set(E.normalize()); m = np.array([.5 if i + 2 < len(x) and x.index[i + 2] in days else 1. for i in range(len(x))]); a, b = dd(gold_book(x, np.ones(len(x)))[0]), dd(gold_book(x, m)[0]); O["gold"] = cmp_(a, b, "2006-01-01"); O["tails"] = dict(bitcoin_today=tail(base[s:END - D]), bitcoin_reduced=tail(btc_books(p, g)[0][s:END - D])); save("c2_releases", O)
def c3():
    B = pd.read_parquet(f"{T3}/best.parquet").fillna(0); a, b = B.btc + B.carry, B.gold; f, _ = volf(); s = "2020-02-01"; v1 = a.rolling(60).std().shift(1); v2 = b.rolling(60).std().shift(1); w = (1 / v1 / (1 / v1 + 1 / v2)).resample("MS").first().reindex(a.index, method="ffill").clip(.2, .8); O = {"split by past risk": cmp_(.5 * a + .5 * b, w * a + (1 - w) * b, s), "average bitcoin share": float(w[s:].mean())}
    k = f["with options"] ** .5; on = B.btc.rolling(3).std() > 0; r = (k / k.rolling(365, min_periods=60).median().shift(1)).reindex(a.index).ffill(); w2 = (.5 / r).clip(.2, .8).resample("MS").first().reindex(a.index, method="ffill").fillna(.5); O["split by option-based forecast"] = cmp_(.5 * a + .5 * b, w2 * a + (1 - w2) * b, s); save("c3_split", O)
if __name__ == "__main__": globals()[sys.argv[1]]()
