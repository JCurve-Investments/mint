"""INTEL-1 part 1: what kinds of force moved the price today, and does that tell us what comes next? usage: causes.py btc|gold|coins|shares"""
from perfect import *
from sklearn.linear_model import Ridge
H = 5
def zz_(s, n=250): return ((s - s.rolling(n, min_periods=60).mean()) / s.rolling(n, min_periods=60).std()).clip(-4, 4)
def met(s): d = pd.read_csv(f"{RAW}/i1/metrics_{s}.csv", parse_dates=["d"]).drop_duplicates("d").set_index("d"); return d[~(d.oi <= 0)]
def split(r, X, n=250):
    """Rolling regression of today's move on today's forces: each force's part of the move, and what is left over (own part). Weights come from the past only."""
    P = pd.DataFrame(0., r.index, X.columns); Z = X.fillna(0).values; y = r.fillna(0).values
    for i in range(n, len(r)):
        if i % 20 == 0 or i == n: sc = Z[i - n:i].std(0) + 1e-12; A_ = Z[i - n:i] / sc; be = np.linalg.solve(A_.T @ A_ + 5 * np.eye(Z.shape[1]), A_.T @ y[i - n:i]) / sc
        P.iloc[i] = Z[i] * be
    P["own"] = r - P.sum(axis=1); return P
def comp(y, F0, F1, t0, end, days, ppy, a=30., tr_mask=None, groups=None):
    """Yearly refits. Statistic a day: standardised forecast times result; F1 (split by cause) against F0 (unsplit)."""
    O = {}
    for nm, X in (("unsplit", F0), ("by cause", F1)):
        o = pd.Series(np.nan, y.index); lab = y.index.get_level_values(0)
        for yr in range(t0, end + 1):
            tr = (lab < pd.Timestamp(f"{yr}-01-01") - (H + 3) * D) & y.notna().values & X.notna().all(axis=1).values; tr = tr if tr_mask is None else tr & tr_mask; te = (lab.year == yr) & X.notna().all(axis=1).values
            if tr.sum() < 200 or not te.any(): continue
            m, s = X[tr].mean(), X[tr].std() + 1e-9; f = Ridge(a * tr.sum() / 500).fit(np.clip((X[tr] - m) / s, -4, 4), np.clip(y[tr], -3, 3) - np.clip(y[tr], -3, 3).mean()); tf = f.predict(np.clip((X[tr] - m) / s, -4, 4)); o[te] = f.predict(np.clip((X[te] - m) / s, -4, 4)) / (tf.std() + 1e-9)
        O[nm] = o
    k = O["unsplit"].notna() & O["by cause"].notna() & y.notna(); k = k if groups is None else k & groups; q = {n: (o[k] * np.clip(y[k] - y[k].mean(), -3, 3)) for n, o in O.items()}; dd = q["by cause"] - q["unsplit"]; g = lambda s: s.groupby(level=0).mean() if isinstance(s.index, pd.MultiIndex) else s; return dict(n=int(k.sum()), link={n: float(st.spearmanr(o[k], y[k])[0]) for n, o in O.items()}, by_cause_alone=test(g(q["by cause"]), ppy), better=test(g(dd), ppy)), O["by cause"]
def table(r, y5, sd, P, flags, k):
    """For days when one cause clearly led (its part over one usual daily move, and the largest): what followed over 1, 5, 21 days, in the direction of the move."""
    l = np.log1p(r.fillna(0)).cumsum(); A_ = pd.concat([P.div(sd, axis=0).abs(), flags], axis=1) if len(flags) else P.div(sd, axis=0).abs(); big = (r.abs() / sd > 1) & k; lead = A_[big].fillna(0).idxmax(axis=1); O = {}
    for c in A_.columns:
        i = lead.index[lead == c]; q = {}
        for h in (1, 5, 21): f = (l.shift(-h - 0) - l) ; z = (np.sign(r[i]) * f[i]).dropna(); q[h] = [float((z > 0).mean()), 100 * float(z.mean()), 100 * float(z.std() / max(len(z) / max(1, h / 5), 2) ** .5)]
        O[c] = dict(days=len(i), usual_size_pct=100 * float(f[i].abs().median()) if len(i) else 0., continues_share_mean_error_by_days=q)
    b = r.index[big]; O["any big day"] = dict(days=len(b), continues_share_mean_error_by_days={h: [float((np.sign(r[b]) * (l.shift(-h) - l)[b] > 0).mean()), 100 * float((np.sign(r[b]) * (l.shift(-h) - l)[b]).mean())] for h in (1, 5, 21)}); return O
def macro(ix):
    f = lambda s, d: np.log(yh(s).close).diff(d) if d else yh(s).close.diff(); L = dict(shares=f("GSPC", 1), dollar=f("DX-Y.NYB", 1), yields=f("TNX", 0), fear=f("VIX", 1)); return pd.DataFrame(L).reindex(ix).fillna(0)
def btc():
    c = partd.T.btcdays()["2019-01-01":]; r = c.pct_change(); sd = pd.Series(K.vol(r.fillna(0).values[None])[0], r.index).shift(1); y = (np.log(c.shift(-H)) - np.log(c)) / (sd.shift(-1) * H ** .5); m = met("BTC"); u = pd.read_csv(f"{RAW}/um_metrics.csv", index_col=0, parse_dates=True).oi; oi = u.resample("D").last(); doi = np.log(oi).diff().reindex(c.index); fu = store("b_btc_funding_8h", "v") if False else None
    x = pd.read_csv(f"{RAW}/exflow.csv", index_col=0, parse_dates=True); x.index = x.index.tz_localize(None); nf = ((x.FlowInExNtv - x.FlowOutExNtv) / x.SplyExNtv).reindex(c.index); mb = pd.read_parquet(f"{RAW}/v2/m1_BTC.parquet", columns=["t", "qv", "buy"]); dy = pd.to_datetime(mb.t.astype("int64") * 60, unit="s").dt.normalize(); g = mb.groupby(dy.values)[["qv", "buy"]].sum(); buy = (2 * g.buy / g.qv - 1).reindex(c.index); vol = np.log(g.qv / g.qv.rolling(30).mean()).reindex(c.index); H_, N, _ = pd.read_pickle(f"{RAW}/v2/news_hours.pkl"); hd = np.log1p(N["event"].resample("D").sum()).reindex(c.index); rel = set(partb.releases().normalize())
    X = pd.DataFrame(dict(macro_shares=macro(c.index).shares, macro_dollar=macro(c.index).dollar, macro_yields=macro(c.index).yields, spot_buying=zz_(buy), exchange_deposits=zz_(nf), leverage=zz_(doi)), c.index); P = split(r, X); Q = pd.DataFrame(dict(macro=P.macro_shares + P.macro_dollar + P.macro_yields, spot_buying=P.spot_buying, exchange_deposits=P.exchange_deposits, leverage=P.leverage, unknown=P.own)); s = sd.replace(0, np.nan); forced = ((doi < doi.rolling(250, min_periods=60).quantile(.2)) * 1.); thin = (vol < vol.rolling(250, min_periods=60).quantile(.3)) * 1.; news = (zz_(hd) > 1) * 1.; ann_ = pd.Series([float(d in rel) for d in c.index], c.index); z1 = r / s
    F0 = pd.DataFrame(dict(day=z1, week=np.log(c).diff(5) / (s * 5 ** .5), month=np.log(c).diff(30) / (s * 30 ** .5))); F1 = pd.concat([Q.div(s, axis=0), Q.rolling(5).sum().div(s * 5 ** .5, axis=0).add_suffix("_week"), F0.month, (z1 * forced).rename("forced_closing"), (z1 * thin).rename("thin_market"), (z1 * news).rename("news_burst"), (z1 * ann_).rename("announcement")], axis=1); k0 = c.index >= "2020-01-01"; F1 = F1.where(pd.Series(k0, c.index)); F1 = F1.apply(lambda q: q.where(~(q.isna() & pd.Series(k0, c.index)), 0.)); res, _ = comp(y, F0, F1, 2022, 2025, None, 365)
    flags = pd.DataFrame(dict(forced_closing=forced * z1.abs() * .9, thin_market=thin * z1.abs() * .5, news_burst=news * z1.abs() * .7, announcement=ann_ * z1.abs() * .8)); T_ = table(r, y, s, Q, flags, pd.Series(k0, c.index)); share = (Q[k0].var() / r[k0].var()); save("causes_btc", dict(C1=res, share_of_moves_explained={a: float(b) for a, b in share.items()}, after_each_cause=T_))
def gold():
    c = yh("GLD").adj["2005-01-01":]; r = c.pct_change(); sd = pd.Series(K.vol(r.fillna(0).values[None])[0], r.index).shift(1); y = (np.log(c.shift(-H)) - np.log(c)) / (sd.shift(-1) * H ** .5); m = macro(c.index); m["other_metals"] = np.log(yh("SLV").close).diff().reindex(c.index).fillna(0); m["other_metals"] -= 0; P = split(r, m); Q = pd.DataFrame(dict(dollar=P.dollar, yields=P.yields, fear=P.fear + P.shares, other_metals=P.other_metals, unknown=P.own)); s = sd.replace(0, np.nan); z1 = r / s; rel = set(partb.releases().normalize()); ann_ = pd.Series([float(d in rel) for d in c.index], c.index); vo = yh("GLD").volume.reindex(c.index); thin = (vo < vo.rolling(60).quantile(.3)) * 1.
    F0 = pd.DataFrame(dict(day=z1, week=np.log(c).diff(5) / (s * 5 ** .5), month=np.log(c).diff(21) / (s * 21 ** .5))); F1 = pd.concat([Q.div(s, axis=0), Q.rolling(5).sum().div(s * 5 ** .5, axis=0).add_suffix("_week"), F0.month, (z1 * thin).rename("thin_market")], axis=1); k = pd.Series(c.index >= "2007-01-01", c.index); res, _ = comp(y, F0, F1.where(k), 2010, 2025, None, 252); fl = pd.DataFrame(dict(announcement=ann_ * z1.abs() * .8, thin_market=thin * z1.abs() * .5)); save("causes_gold", dict(C2=res, share_of_moves_explained={a: float(b) for a, b in (Q[k].var() / r[k].var()).items()}, after_each_cause=table(r, y, s, Q, fl, k)))
def coins():
    import faster; S = "BTC ETH XRP SOL BNB DOGE ADA LTC LINK TRX ETC".split(); cl, q, by = {}, {}, {}
    for s in S: d = pd.read_parquet(f"{RAW}/v2/m1_{s}.parquet", columns=["t", "c", "qv", "buy"]); dy = pd.to_datetime(d.t.astype("int64") * 60, unit="s").dt.normalize().values; g = d.groupby(dy); cl[s] = g.c.last(); a = g[["qv", "buy"]].sum(); q[s] = np.log(a.qv / a.qv.rolling(30).mean()); by[s] = 2 * a.buy / a.qv - 1
    C = pd.DataFrame(cl); C = C[C.index < END]; R = C.pct_change(); L0, L1, Y, G = [], [], [], []
    for s in S:
        m = met(s); r = R[s]; sd = pd.Series(K.vol(r.fillna(0).values[None])[0], r.index).shift(1).replace(0, np.nan); mk = R[[x for x in ("BTC", "ETH") if x != s]].mean(axis=1); X = pd.DataFrame(dict(market=mk, leverage=zz_(np.log(m.oi).diff().reindex(r.index)), buying=zz_(by[s].reindex(r.index)))); P = split(r, X); own = r if s in ("BTC", "ETH") else r; y = (np.log(C[s].shift(-H)) - np.log(C[s])) / (sd.shift(-1) * H ** .5) - (0 if s in ("BTC", "ETH") else 0); z1 = r / sd; doi = np.log(m.oi).diff().reindex(r.index); cr = zz_(np.log(m.crowd).reindex(r.index)); tp = zz_(np.log(m.top).reindex(r.index)); forced = (doi < doi.rolling(250, min_periods=60).quantile(.2)) * 1.; f0 = pd.DataFrame(dict(day=z1, week=np.log(C[s]).diff(5) / (sd * 5 ** .5), month=np.log(C[s]).diff(30) / (sd * 30 ** .5))); f1 = pd.concat([P.div(sd, axis=0), P.rolling(5).sum().div(sd * 5 ** .5, axis=0).add_suffix("_week"), f0.month, (z1 * forced).rename("forced"), cr.rename("crowd"), tp.rename("top_traders")], axis=1); k = f0.index >= "2022-02-01"
        for A_, f in ((L0, f0), (L1, f1)): f = f[k].copy(); f.index = pd.MultiIndex.from_product([f.index, [s]]); A_.append(f)
        y = y[k]; y.index = L0[-1].index; Y.append(y)
    F0, F1, y = pd.concat(L0), pd.concat(L1), pd.concat(Y); nm = y.index.get_level_values(1); res, _ = comp(y, F0, F1.fillna(0), 2023, 2025, None, 365, tr_mask=np.isin(nm, ["BTC", "ETH"]), groups=pd.Series(~np.isin(nm, ["BTC", "ETH"]), y.index)); save("causes_coins", dict(C3=res))
def shares():
    import dips as Dp
    O = {}
    for nm, L in (("shares", Dp.SHARE), ("funds", Dp.USED + Dp.NEWF)):
        A_ = {p: ybar(p) for p in L if os.path.exists(f"{RAW}/{p}.json")}; C = pd.DataFrame({p: a.adj for p, a in A_.items()})["2000-01-01":]; V = pd.DataFrame({p: a.volume for p, a in A_.items()}).reindex(C.index); R = C.pct_change().clip(-.5, .5); mk = R.mean(axis=1); cv = R.rolling(120, min_periods=80).cov(mk); be = cv.div(mk.rolling(120, min_periods=80).var(), axis=0).shift(1); own = R - be.mul(mk, axis=0); s = own.rolling(60, min_periods=40).std(); o5 = own.rolling(5).sum() / (s * 5 ** .5); lv = np.log(V.where(V > 0)); hv = (lv.rolling(5).mean() - lv.rolling(60, min_periods=40).mean()); hv = hv.sub(hv.median(axis=1), axis=0); w = np.arange(len(C)) % 5 == 4
        def ls(sc):
            z = sc[w]; W = z.rank(axis=1, pct=True) - .5; W = W.div(W.abs().sum(axis=1), axis=0).fillna(0); f = (C.shift(-6) / C.shift(-1) - 1)[w]; b = be[w].fillna(1); g = (W * f).sum(axis=1) - (W * b).sum(axis=1) * (W * 0 + 0).sum(axis=1); co = .001 * (W - W.shift(1).fillna(0)).abs().sum(axis=1); return (g - co)[:-2], g[:-2]
        for n2, sc in (("reverse thin own moves", -o5.where(hv < 0)), ("follow busy own moves", o5.where(hv > 0)), ("reverse all own moves", -o5)): a, b = ls(sc); O[f"{nm}, {n2}"] = dict(net=dict(per_year=5040 * a.mean(), sharpe=sh(a, 50.4), **test(a, 50.4)), before_costs=5040 * b.mean())
    save("causes_shares", O)
def newsdrift():
    """Follow-up C5: on Bitcoin, big days with a burst of headlines kept going (25 days). Same question on eight other coins with headlines that name the coin."""
    import faster; h, _, _ = heads(); h = h[(h.t >= "2020-01-01") & (h.t < "2024-01-01")]; NM = dict(ETH="ethereum|\\beth\\b", XRP="ripple|\\bxrp\\b", SOL="solana|\\bsol\\b", BNB="binance coin|\\bbnb\\b", DOGE="doge", ADA="cardano|\\bada\\b", LTC="litecoin|\\bltc\\b", LINK="chainlink"); L = []
    for s, pt in NM.items():
        d = pd.read_parquet(f"{RAW}/v2/m1_{s}.parquet", columns=["t", "c"]); c = pd.Series(d.c.values, pd.to_datetime(d.t.values.astype("int64") * 60, unit="s")); c = c.groupby(c.index.normalize()).last()["2019-11-01":"2024-01-31"]; r = c.pct_change(); sd = r.ewm(alpha=.06, min_periods=30).std().shift(1); n = np.log1p(h[h.title.str.contains(pt, case=False)].t.dt.normalize().value_counts()).reindex(c.index).fillna(0); z = zz_(n); y = np.sign(r) * (np.log(c.shift(-5)) - np.log(c)) / (sd * 5 ** .5); big = (r.abs() / sd > 1) & (c.index < "2024-01-01") & z.notna(); L.append(pd.DataFrame(dict(d=c.index, s=s, y=y, pct=np.sign(r) * (c.shift(-5) / c - 1) * 100, news=(z > 1), size=r.abs() / sd))[big])
    x = pd.concat(L).dropna(); a, b = x[x.news], x[~x.news]; day = lambda q: q.groupby("d").pct.mean(); O = dict(big_days=len(x), with_news=len(a), dates_with_news=a.d.nunique(), continues_pct=[a.pct.mean(), b.pct.mean()], share=[float((a.pct > 0).mean()), float((b.pct > 0).mean())], after_costs=test(day(a) / 100 - .0012, 80, 12), by_coin={s: [int((a.s == s).sum()), float(a[a.s == s].pct.mean())] for s in NM}); save("causes_newsdrift", O)
if __name__ == "__main__": globals()[sys.argv[1]]()
