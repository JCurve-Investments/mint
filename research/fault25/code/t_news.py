"""Tests 1 NEWS-PROB, 2 NEWS-SIZE, 3 V2-NEWSWARN, 4 LIVE-LEARNER on headlines with their true times. usage: t_news.py calls | size | warn"""
from t_trend import *
sys.path[:0] = ["/home/user/mint/research/p226/teams/news", "/home/user/mint/research/final109/teams/news/code"]
def ev(): r = pd.read_parquet(f"{F}/ev_true.parquet").sort_values("made").reset_index(drop=True); r["day"] = pd.to_datetime(r.made).dt.floor("D"); r["sig1"] = r.sigma / 100; return r[r.d1.notna()].reset_index(drop=True)
def logit(X, y, lam):
    w = np.zeros(X.shape[1]); L = np.eye(len(w)) * lam; L[0, 0] = 1e-6
    for _ in range(25): p = 1 / (1 + np.exp(-X @ w)); w = w - np.linalg.solve((X * (p * (1 - p))[:, None]).T @ X + L, X.T @ (p - y) + L @ w)
    return w
def dayb(num, den, day, L=20, B=3000): g = pd.DataFrame(dict(a=num, n=den)).groupby(np.asarray(day)).sum(); g = g.reindex(pd.date_range(g.index[0], g.index[-1]), fill_value=0.); s = b._sums(g.values.T, L, B, 5); v = float(g.a.sum() / g.n.sum()); e = float((s[0] / np.maximum(s[1], 1e-9)).std()); return dict(value=round(v, 4), se=round(e, 4), p=round(float(st.norm.sf(v / e)), 4), n=int(g.n.sum()))
def rlink(x, y, day): a = pd.Series(np.asarray(x, float)).rank(); c = pd.Series(np.asarray(y, float)).rank(); a = (a - a.mean()) / a.std(); c = (c - c.mean()) / c.std(); return dayb((a * c).values, np.ones(len(a)), day)
def account(side, r, cost=.001, cap=1., win=24):
    """Every traded event holds its side for 24 h in equal slices of the average number of events a day; opposite calls cancel; hourly book on Bitcoin."""
    h = pd.read_parquet(f"{RAW}/news/btc1h.parquet").c; h = h["2019-11-01":]; t = pd.to_datetime(r.made).dt.ceil("h"); x = pd.Series(np.asarray(side, float)).groupby(t.values).sum().reindex(h.index + pd.Timedelta(hours=1), fill_value=0.); hd = x.rolling(win, min_periods=1).sum(); n = pd.Series((np.asarray(side) != 0) * 1.).groupby(t.values).sum().reindex(x.index, fill_value=0.).rolling(win * 90, min_periods=win * 20).sum() / 90; w = (hd / n.shift(1).clip(lower=1)).clip(-cap, cap).fillna(0); rt = h.pct_change().fillna(0); w.index = h.index; q = w.shift(1).fillna(0); out = []
    for k in (0, 1, 2): z = q * rt - q.diff().abs().fillna(0) * cost * k; out.append(z.groupby(z.index.floor("D")).sum()[: END - D])
    return out
FEAT = ["stated", "rule", "lib", "vol", "bs", "trend", "react", "src", "age", "old", "nsim"]
def feats(r): s = r["side"].astype(float); return pd.DataFrame(dict(stated=(r.prob - .5) * 10, rule=r.rule * s, lib=r.lib * s, vol=r.vol_vote * s, bs=r.bs_vote * s, trend=(r.trend / r.sigma).clip(-3, 3) * s, react=(r.react / r.sigma).clip(-3, 3) * s, src=np.log(r.n_made), age=np.log(r.age) / 2, old=r.old * 1., nsim=r.nsim / 3 - 1, down=(s < 0) * 1.))
def calls():
    r = ev(); o = dict(events=len(r), span=[str(r.made.min())[:10], str(r.made.max())[:10]]); c = r[r.side != 0].reset_index(drop=True); X = feats(c); y = (np.sign(c.d1) == c.side) * 1.; ret = c.side * c.d1 / 100; o["called"] = len(c); o["right"] = round(float(y.mean()), 3); g = np.random.default_rng(1)
    def walk(X, y, lam=100.):
        p = pd.Series(np.nan, X.index); b0 = p.copy(); W = {}
        for q in range(2021, 2026):
            tr = (c.made < pd.Timestamp(f"{q}-01-01") - 2 * D); te = c.made.dt.year == q
            if not te.any(): continue
            A = np.c_[np.ones(tr.sum()), X[tr]]; w = logit(A, y[tr].values, lam); p[te] = 1 / (1 + np.exp(-np.c_[np.ones(te.sum()), X[te]] @ w)); b0[te] = y[tr].mean(); W[q] = np.round(w, 3).tolist()
        return p, b0, W
    yp = (g.random(len(c)) < 1 / (1 + np.exp(-(.35 * X.rule + .3 * X.src - .2)))) * 1.; p, _, _ = walk(X, yp); k = c.made >= "2022"; o["control: link when a real skill is planted"] = rlink(p[k], yp[k], c.day[k]); yn = pd.Series((g.random(len(c)) < y.mean()) * 1.); p, _, _ = walk(X, yn); o["control: link when nothing is there"] = rlink(p[k], yn[k], c.day[k])
    p, b0, W = walk(X, y); k = (c.made >= "2022") & p.notna(); o["stated chance: link with being right"] = rlink(c.prob[k], y[k], c.day[k]); o["PRIMARY fitted chance: link with being right"] = rlink(p[k], y[k], c.day[k]); o["fitted: link with the signed result"] = rlink(p[k], (ret / c.sig1)[k], c.day[k]); o["Brier gain over the plain rate, thousandths"] = dayb(1000 * ((b0 - y) ** 2 - (p - y) ** 2)[k], np.ones(k.sum()), c.day[k]); o["weights 2025"] = dict(zip(["base"] + list(X), W[max(W)])); q5 = pd.qcut(p[k], 5, labels=False, duplicates="drop"); o["right by fifth of fitted chance"] = y[k].groupby(q5).mean().round(3).tolist(); o["fitted by fifth"] = p[k].groupby(q5).mean().round(3).tolist(); q6 = pd.qcut(c.prob[k].rank(method="first"), 5, labels=False); o["right by fifth of stated chance"] = y[k].groupby(q6).mean().round(3).tolist(); o["stated by fifth"] = c.prob[k].groupby(q6).mean().round(3).tolist()
    sd = pd.Series(0., c.index)
    for q in range(2021, 2026):
        tr = c.made < pd.Timestamp(f"{q}-01-01") - 2 * D; te = c.made.dt.year == q; u = (ret / c.sig1)[tr]; aw, al = u[u > 0].mean(), -u[u <= 0].mean(); e = (p * aw - (1 - p) * al) * c.sig1; sd[te & (e > .002)] = 1.; sd[te & (e < -.002)] = 0.
    for nm, s_ in (("trades with a positive expected value only", sd * c.side), ("every call", (c.made >= "2021") * c.side * 1.)):
        P = [x["2021":"2025-01-31"] for x in account(s_.values, c)]; o[nm] = dict(trades=int((s_ != 0).sum()), before=sr(P[0])["sr"], after=sr(P[1]), doubled=sr(P[2])["sr"], mint=mint(*P))
        if nm[0] == "t": series("NEWS-PROB", P[1])
    save("news_prob", o)
    # 4: the live learner. Facts of the moment, one event at a time, results known after 24 h; forecasts the next day's move itself, so it may trade against the call or not at all.
    X = pd.DataFrame(dict(one=1., rule=r.rule, lib=r.lib, side=r.side, vol=r.vol_vote, bs=r.bs_vote, trend=(r.trend / r.sigma).clip(-3, 3) / 1.5, react=(r.react / r.sigma).clip(-3, 3), rule_src=r.rule * np.log(r.n_made), rule_new=r.rule * (r.age < 30), old=r.old * 1., f1=(r.f == "B1") * 1., f2=(r.f == "B2") * 1.)).astype(float); yy = (r.d1 / r.sigma).clip(-4, 4).values; mt = pd.to_datetime(r.made).values; day1 = np.timedelta64(24, "h")
    def online(X, yy, lam=300., frozen=None):
        A = np.eye(X.shape[1]) * lam; v = np.zeros(X.shape[1]); f = np.full(len(X), np.nan); j = 0; w = v; Xv = X.values; last = None
        for i in range(len(X)):
            while j < i and mt[j] + day1 <= mt[i] and (frozen is None or j < frozen): A += np.outer(Xv[j], Xv[j]); v = v + Xv[j] * yy[j]; j += 1; last = None
            if last is None: w = np.linalg.solve(A, v); last = 1
            f[i] = Xv[i] @ w if j >= 200 else np.nan
        return f, w
    o = {}; yr_ = g.standard_normal(len(X)); f, _ = online(X, yr_ + .2 * X.rule.values); k = np.arange(len(X)) >= 500; o["control: link, planted rule skill"] = rlink(f[k], (yr_ + .2 * X.rule.values)[k], r.day[k]); f, _ = online(X, yr_); o["control: nothing planted"] = rlink(f[k], yr_[k], r.day[k]); fl, w = online(X, yy); fz, _ = online(X, yy, frozen=500); o["learner: link with next day"] = rlink(fl[k], yy[k], r.day[k]); o["frozen after 500: link"] = rlink(fz[k], yy[k], r.day[k]); o["weights at the end"] = dict(zip(X, np.round(w, 4).tolist())); P = {}
    for nm, f in (("learner", fl), ("frozen", fz)): e = np.where(np.isfinite(f) & k, f, 0) * r.sig1.values; s_ = np.where(np.abs(e) > .002, np.sign(e), 0.); P[nm] = [x[str(r.made[500])[:10]:"2025-01-31"] for x in account(s_, r)]; o[nm + " book"] = dict(trades=int((s_ != 0).sum()), of=int(k.sum()), before=sr(P[nm][0])["sr"], after=sr(P[nm][1]), doubled=sr(P[nm][2])["sr"])
    o["PRIMARY learner, net"] = o["learner book"]["after"]; o["learner over frozen"] = eqgain(P["frozen"][1], P["learner"][1]); o["mint"] = mint(*P["learner"]); lg = pd.read_parquet(f"{RAW}/t3/px.parquet").btc.reindex(P["learner"][1].index).fillna(0); o["simply holding Bitcoin, same days"] = sr(lg)["sr"]; o["learner over holding Bitcoin"] = eqgain(lg, P["learner"][1]); o["link of the book with Bitcoin"] = round(float(lg.corr(P["learner"][1])), 2); series("LIVE-LEARNER", P["learner"][1]); save("live_learner", o)
def wfit(z, cols, qs, lag=2):
    """Pooled least squares, refitted at every date of qs on finished days."""
    p = pd.Series(np.nan, z.index); d = z.index.get_level_values(0); nq = list(qs) + [END]
    for a, e in zip(nq[:-1], nq[1:]):
        tr = d < a - lag * D; te = (d >= a) & (d < e)
        if tr.sum() < 300 or not te.any(): continue
        M_ = np.c_[np.ones(tr.sum()), z.loc[tr, cols]]; w = np.linalg.solve(M_.T @ M_ + 1e-3 * np.eye(M_.shape[1]), M_.T @ z.y[tr].values); p[te] = np.c_[np.ones(te.sum()), z.loc[te, cols]] @ w
    return p
def size():
    o = {}; from build import N; from heads import heads; from shift import true
    h = heads(); h["t"] = pd.to_datetime(true(h.t)); M_ = {c: h.title.str.contains(p, regex=True).values.astype(bool).copy() for c, p in N.items()}; M_["LUNA"] &= ~M_["LUNC"]; M_["ETH"] &= ~M_["ETC"] | h.title.str.contains(r"\bETH\b", regex=True).values; n = sum(m.astype(int) for m in M_.values()); W = coins(); r = W["r"]; hd = h.t.dt.floor("D"); C = pd.DataFrame({c: pd.Series(m & (n <= 3)).groupby(hd.values).sum() for c, m in M_.items() if c in r}).reindex(r.index, fill_value=0.).fillna(0); C = C["2019-11-01":"2025-01-31"]; ix = C.index
    lr = np.log(W["h"] / W["l"]).where(lambda q: q > 1e-4).pipe(np.log).reindex(ix)[C.columns]; b_ = np.log(pd.DataFrame(index=ix, data=dict(x=1)).x * 0 + 1); al = lr.mean(axis=1); s = lambda q: q.stack(); cc = np.log1p(C); X = pd.DataFrame(dict(y=s(lr.shift(-1)), d=s(lr), w=s(lr.rolling(7, min_periods=4).mean()), m=s(lr.rolling(30, min_periods=15).mean()), q=s(lr.rolling(120, min_periods=60).mean()), mk=s(pd.DataFrame({c: al for c in lr}).where(lr.notna())), up=s(W["r"].reindex(ix)[C.columns].abs().clip(upper=.5)), n=s(cc), nx=s(cc - cc.rolling(60, min_periods=30).mean().shift(1)))).dropna(); X.index.names = ["d", "c"]; base = ["d", "w", "m", "q", "mk", "up"]; qs = pd.date_range("2021-07-01", "2025-01-01", freq="QS"); o["coins"] = int(X.index.get_level_values(1).nunique()); hf = X.index.get_level_values(1).map(half)
    def comp(X, k=slice(None)): p0, p1 = wfit(X, base, qs), wfit(X, base + ["n", "nx"], qs); z = ((X.y - p0) ** 2 - (X.y - p1) ** 2).dropna(); e0 = ((X.y - p0) ** 2).dropna(); a = dayb(z.values, np.ones(len(z)), z.index.get_level_values(0), 28); a["gain_pct"] = round(100 * a["value"] / float(e0.mean()), 2); return a
    o["PRIMARY headline count, coins, next day's range"] = comp(X); g = np.random.default_rng(2); Z = X.copy(); Z["y"] = Z.y + .05 * Z.nx; o["control: planted"] = comp(Z); Z = X.copy(); pm = g.permutation(len(Z)); Z["n"], Z["nx"] = X.n.values[pm], X.nx.values[pm]; o["control: headlines shuffled"] = comp(Z); Z = X.copy(); Z["y"] = np.nan; o["set A / set B"] = [comp(X[hf == q])["gain_pct"] for q in "AB"]
    r_ = ev(); q = r_[["made", "day"]].copy(); q["y"] = np.log((r_.d1.abs() / r_.sigma).clip(lower=.02)); q["vol"] = np.log(r_.sigma); q["mv"] = np.log((r_.trend.abs() / r_.sigma).clip(lower=.02)); q["re"] = np.log((r_.react.abs() / r_.sigma).clip(lower=.02)); q["src"] = np.log(r_.n_made); q["mid"] = np.log(r_.mid / r_.sigma); 
    for f in ("B1", "B2"): q[f] = (r_.f == f) * 1.; q[f + "s"] = q[f] * q.src
    past = pd.Series(np.nan, q.index)
    for f in r_.f.unique():
        i = r_.f == f; v = q.y[i]; e = v.expanding(20).mean().values; at = np.searchsorted(r_.made[i].values, r_.made[i].values - np.timedelta64(24, "h")) - 1; past[i] = np.where(at >= 0, e[np.maximum(at, 0)], np.nan)
    q["past"] = past; q = q.dropna(); q.index = pd.MultiIndex.from_arrays([q.day, range(len(q))]); qs2 = pd.date_range("2022-01-01", "2025-01-01", freq="QS")
    for nm, add in (("same kind's past size, sources", ["B1", "B2", "B1s", "B2s", "src", "past"]), ("MINT's own stated size", ["mid"])): p0, p1 = wfit(q, ["vol", "mv", "re"], qs2), wfit(q, ["vol", "mv", "re"] + add, qs2); z = ((q.y - p0) ** 2 - (q.y - p1) ** 2).dropna(); a = dayb(z.values, np.ones(len(z)), z.index.get_level_values(0)); a["gain_pct"] = round(100 * a["value"] / float(((q.y - p0) ** 2).mean()), 2); o["Bitcoin events, " + nm] = a
    # money: a coin trend book sized by each forecast
    p0, p1 = wfit(X, base, qs).unstack(), wfit(X, base + ["n", "nx"], qs).unstack(); rr = r.reindex(ix)[p0.columns]; lp = np.log1p(rr.fillna(0)).cumsum(); on = (lp.diff(30) > 0).astype(float).where(rr.notna() & p0.notna()); P = [[(money((on * (.03 / np.exp(p)).clip(upper=2)), rr, .0015, None, k)["2021-07":].sum(axis=1) / on["2021-07":].notna().sum(axis=1).clip(lower=1)) for k in (0, 1, 2)] for p in (p0, p1)]; o["money: size with headlines against without"] = eqgain(P[0][1], P[1][1]); o["doubled"] = eqgain(P[0][2], P[1][2])["gain"]; o["mint without"] = mint(*P[0])["points"]; m = mint(*P[1]); o["mint with"] = m["points"]; save("news_size", o)
def warn():
    from heads import heads; from shift import true; o = {}; h = heads(); t = pd.to_datetime(true(h.t)); bt = h.title.str.contains(r"\b(?:bitcoin(?! cash)|btc|crypto\w*)\b", case=False, regex=True).values; q = pd.read_parquet(f"{RAW}/news/btc1h.parquet"); lr = np.log(q.c).diff(); v = np.log(((lr ** 2).groupby(lr.index.floor("D")).sum() ** .5).clip(lower=1e-3)); ix = v["2019-11-05":"2025-01-31"].index; n = pd.Series(1., t[bt].values if hasattr(t[bt], "values") else t[bt]).groupby(lambda x: x.floor("D")).sum().reindex(ix, fill_value=0.); bad = pd.Series(h.title.str.contains(r"\b(?:crash\w*|plunge\w*|hack\w*|bankrupt\w*|ban(?:s|ned)?|lawsuit|sue[sd]?|collapse\w*|liquidat\w*|halt\w*|sell-?off|fraud|probe)\b", case=False, regex=True).values[bt] * 1., t[bt].values if hasattr(t[bt], "values") else t[bt]).groupby(lambda x: x.floor("D")).sum().reindex(ix, fill_value=0.)
    ex = np.log1p(n) - np.log1p(n).rolling(60, min_periods=30).mean().shift(1); eb = np.log1p(bad) - np.log1p(bad).rolling(60, min_periods=30).mean().shift(1); z = pd.DataFrame(dict(y=v.shift(-1), d=v, w=v.rolling(7).mean(), m=v.rolling(30).mean(), ex=ex, eb=eb)).reindex(ix).dropna(); z.index = pd.MultiIndex.from_arrays([z.index, range(len(z))]); qs = pd.date_range("2021-01-01", "2025-01-01", freq="QS"); p0, p1 = wfit(z, ["d", "w", "m"], qs), wfit(z, ["d", "w", "m", "ex", "eb"], qs); e = ((z.y - p0) ** 2 - (z.y - p1) ** 2).dropna(); a = dayb(e.values, np.ones(len(e)), e.index.get_level_values(0), 28); a["gain_pct"] = round(100 * a["value"] / float(((z.y - p0) ** 2).mean()), 2); o["headlines added to past volatility: forecast gain"] = a
    f1 = p1.droplevel(1).dropna(); f0 = p0.droplevel(1).dropna(); M_ = b.mint()
    for nm, f in (("with headlines", f1), ("past volatility only", f0), ("headline part alone", f1 - f0)):
        w = (f > f.rolling(90, min_periods=60).quantile(.95).shift(1)); w1 = w.shift(1, freq="D"); w1 = w1[(w1.index < END)]; sh = float(w1.mean()); a, _ = b.multiply(mb=pd.Series(np.where(w1, .5, 1.), w1.index)); a2, _ = b.multiply(mb=pd.Series(np.where(w1, .5, 1.), w1.index), cm=2.); tw, _ = b.multiply(mb=pd.Series(1 - sh / 2, w1.index), cm=0.); s0, s1 = str(w1.index[0])[:10], str(w1.index[-1])[:10]; o[("PRIMARY " if nm == "with headlines" else "") + nm] = dict(warned_days=round(sh, 3), over_twin=eqgain(tw[s0:s1], a[s0:s1]), doubled=eqgain(tw[s0:s1], a2[s0:s1])["gain"], over_mint=eqgain(M_.best[s0:s1], a[s0:s1])["gain"], fall_mint=round(100 * b.drawdown(M_.best[s0:s1]), 2), fall_new=round(100 * b.drawdown(a[s0:s1]), 2), next_day_size_after_warning=round(float((np.exp(v.reindex(w1.index)[w1.values]).mean() / np.exp(v.reindex(w1.index)).mean())), 2)); 
        if nm == "with headlines": series("V2-NEWSWARN", a[s0:s1])
    save("news_warn", o)
if __name__ == "__main__": globals()[sys.argv[1]]()
